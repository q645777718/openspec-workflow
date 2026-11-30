"""Deterministic tests; the fake worker is not a real SDK/provider run."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
sys.path.insert(0,str(Path(__file__).resolve().parent))
from _legacy_fixture import register_legacy_fixture
import workflow_run as W
import verify as V
import targetctl as TC


class PolicyTests(unittest.TestCase):
    def test_path_policy(self):
        for p in ('../a','a/../b','/etc/passwd','a//b','a/.git/config','a\\b','C:foo','a/./b'):
            with self.subTest(path=p), self.assertRaises(W.Rejected):
                W.canonical(p)
        self.assertEqual(W.canonical('src/main.py'),'src/main.py')

    def test_write_policy(self):
        self.assertTrue(W.write_allowed('src/main.py',['src/']))
        self.assertTrue(W.write_allowed('src/pkg/main.py',['src/**/*.py']))
        for p in ('src2/main.py','openspec/config.yaml','scripts/verify.py','workpad.md','src/workpad.md'):
            self.assertFalse(W.write_allowed(p,['src/'] if p.startswith('src2') else ['**']))

    def test_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); (root/'src').symlink_to('/tmp',target_is_directory=True)
            with self.assertRaises(W.Rejected): W.read_file(root,'src/file.py',True)

    def test_read_only_no_write(self):
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(W.Rejected):
            W.snapshot(Path(tmp),[],['src/a.py'],{'collaboration':'read_only_parallel','write_set':['src/']})

    def test_missing_read_rejected_and_new_file_allowed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); (root/'src').mkdir()
            with self.assertRaises(W.Rejected): W.snapshot(root,['src/a.py'],[],{'write_set':[]})
            self.assertEqual(W.snapshot(root,[],['src/a.py'],{'write_set':['src/']}),{'src/a.py':None})

    def test_binary_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'x').write_bytes(b'\xff\0')
            with self.assertRaises(W.Rejected): W.read_file(root,'x')

    def test_exclusive_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'out.json'; W.write_result(out,{'first':True})
            with self.assertRaises(FileExistsError): W.write_result(out,{'second':True})
            self.assertEqual(json.loads(out.read_text()),{'first':True})


class ResultTests(unittest.TestCase):
    def setUp(self):
        self.request={'taskId':'T01','attemptId':'a','writePaths':['src/a.py'],'limits':{'tokens':100,'toolCalls':3}}
        self.result={'version':1,'taskId':'T01','attemptId':'a','status':'CANDIDATE','usage':{'inputTokens':10,'outputTokens':5,'usageEvents':1,'toolCalls':1},'edits':{'src/a.py':'new'}}
    def test_good_candidate(self): self.assertEqual(W.validate_result(self.request,self.result),{'src/a.py':'new'})
    def test_identity_mismatch(self):
        self.result['attemptId']='old'
        with self.assertRaises(W.Rejected): W.validate_result(self.request,self.result)
    def test_unauthorized_edit(self):
        self.result['edits']['scripts/verify.py']='fake'
        with self.assertRaises(W.Rejected): W.validate_result(self.request,self.result)
    def test_budget_overrun(self):
        self.result['usage']['inputTokens']=101
        with self.assertRaises(W.Rejected): W.validate_result(self.request,self.result)
    def test_no_telemetry(self):
        self.result['status']='NOT_EVALUATED'
        with self.assertRaises(W.NotEvaluated): W.validate_result(self.request,self.result)
    def test_invalid_counter(self):
        self.result['usage']['toolCalls']=True
        with self.assertRaises(W.Rejected): W.validate_result(self.request,self.result)
    def test_worker_unavailable(self):
        with patch.object(W.subprocess,'run',side_effect=FileNotFoundError):
            with self.assertRaises(W.NotEvaluated): W.call_worker(self.request,1)


class EntryTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name).resolve();self.target=self.base/'target';self.change=self.target/'openspec/changes/demo'
        shutil.copytree(ROOT/'docs/testing/evidence/risk-profile-demo',self.change);register_legacy_fixture(self.target,self.change.name)
        (self.target/'src').mkdir();(self.target/'src/a.py').write_text('VALUE=1\n')
        self.task={'task_id':'T01','title':'implement A','goal':'implement A value','scope':'only source A','inputs':[{'artifact':'execution-contract.md','version':'revision:abcdef123456'}],'outputs':['src/a.py'],'acceptance':['VALUE becomes 2'],'owner':'engineering-backend-architect','depends_on':[],'write_set':['src/'],'test_command':'python -m unittest','expected_evidence':['evidence/T01.md'],'collaboration':'serial','status':'pending','status_log':[{'at':'2026-01-01T00:00:00Z','from':'','to':'pending','reason':'created'}]}
        self.graph={'version':1,'change':'demo','authority':'workpad','collaboration':{'mode':'serial','rationale':'only one source module changes','platform_supports_parallel':False},'tasks':[self.task]}
        self.save_graph();self.set_baselines()
        self.args=argparse.Namespace(target=str(self.target),change_dir=str(self.change),task='T01',read=[],write=['src/a.py'],provider='fake',model='fake',out=str(self.base/'candidate.json'),timeout=30,tokens=100,tool_calls=5)
    def save_graph(self): (self.change/'task-graph.json').write_text(json.dumps(self.graph))
    def set_baselines(self):
        p=self.change/'workpad.md';lines=p.read_text().splitlines();gate_paths=V.load_gate_paths(str(ROOT))
        for i,line in enumerate(lines):
            if line.startswith(('| G0 ','| G2 ')):
                cells=line.split('|');gid=cells[1].strip();rels=V.gate_files(gate_paths,gid,'demo',str(self.target));cells[3]=' '+V.aggregate(rels,str(self.target))+' ';lines[i]='|'.join(cells)
        p.write_text('\n'.join(lines)+'\n')
    def fake_worker(self,request,timeout,**_kwargs):
        return {'version':1,'taskId':request['taskId'],'attemptId':request['attemptId'],'status':'CANDIDATE','usage':{'inputTokens':10,'outputTokens':5,'usageEvents':1,'toolCalls':1},'edits':{'src/a.py':'VALUE=2\n'}}
    def test_real_gate_and_fake_worker_candidate_no_apply(self):
        with patch.object(W,'call_worker',side_effect=self.fake_worker) as worker:
            self.assertEqual(W.execute(self.args),0);self.assertEqual(worker.call_count,1)
        result=json.loads(Path(self.args.out).read_text())
        self.assertEqual(result['businessGate'],'NOT_EVALUATED');self.assertEqual(result['changes'][0]['content'],'VALUE=2\n')
        self.assertEqual((self.target/'src/a.py').read_text(),'VALUE=1\n')
        self.assertEqual(json.loads((self.change/'task-graph.json').read_text())['tasks'][0]['status'],'pending')
        self.assertTrue((self.change/'.flow/dispatch-T01.json').exists())
    def test_stale_g2_blocks_before_worker(self):
        p=self.change/'design.md';p.write_text(p.read_text()+'\nchanged')
        with patch.object(W,'call_worker') as worker,self.assertRaises(W.Rejected): W.execute(self.args)
        worker.assert_not_called();self.assertFalse(Path(self.args.out).exists())
    def test_unverified_gate_blocks_before_worker(self):
        p=self.change/'workpad.md';p.write_text(p.read_text().replace('| true |','| false |',1))
        with patch.object(W,'call_worker') as worker,self.assertRaises(W.Rejected): W.execute(self.args)
        worker.assert_not_called()
    def test_dependency_blocks_before_worker(self):
        other=dict(self.task,task_id='T02',depends_on=[]);self.task['depends_on']=['T02'];self.graph['tasks']=[other,self.task];self.save_graph()
        with patch.object(W,'call_worker') as worker,self.assertRaises(W.Rejected): W.execute(self.args)
        worker.assert_not_called()
    def test_input_drift_rejects(self):
        def drift(request,timeout,**_kwargs):
            (self.target/'src/a.py').write_text('external edit');return self.fake_worker(request,timeout)
        with patch.object(W,'call_worker',side_effect=drift),self.assertRaises(W.Rejected): W.execute(self.args)
        self.assertFalse(Path(self.args.out).exists())
    def test_symlink_flow_rejected(self):
        (self.change/'.flow').symlink_to(self.base,target_is_directory=True)
        with patch.object(W,'call_worker') as worker,self.assertRaises(W.Rejected): W.execute(self.args)
        worker.assert_not_called()
    def test_target_install_includes_runtime(self):
        expected={'scripts/workflow_run.py','scripts/workflow_ctl.py','runtime/cline/worker.mjs',
                  'runtime/cline/protocol.mjs','runtime/cline/sdk-adapter.mjs',
                  'runtime/cline/package.json','runtime/cline/package-lock.json','scripts/wf/policy.py'}
        self.assertTrue(expected.issubset(TC.source_files()))
        result=subprocess.run([sys.executable,str(ROOT/'scripts/targetctl.py'),'init','--target',str(self.target)],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
        for path in expected: self.assertTrue((self.target/'.openspec-workflow'/path).is_file(),path)
        doctor=subprocess.run([sys.executable,str(ROOT/'scripts/targetctl.py'),'doctor','--target',str(self.target),'--json'],capture_output=True,text=True)
        payload=json.loads(doctor.stdout)
        checks={c['check']:c for c in payload['checks']}
        self.assertIn('install-dir',checks); self.assertTrue(checks['install-dir']['ok'])
        self.assertIn('runtime-deps',checks); self.assertFalse(checks['runtime-deps']['ok'])  # not npm ci'd here
        self.assertEqual(doctor.returncode,2)


if __name__=='__main__': unittest.main()
