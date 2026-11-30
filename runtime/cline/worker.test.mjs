// Unit tests for the worker policy layer. The fake adapter below implements the
// same shape as @cline/sdk 0.2.2 (subscribe/run/abort/snapshot), but it is not a
// substitute for the real-SDK integration test in tests/test_cline_real_sdk.py.
import test from 'node:test';
import assert from 'node:assert/strict';
import { execute } from './worker.mjs';

const request = (overrides = {}) => ({
  version: 1, taskId: 'T01', attemptId: 'a', provider: 'fake', model: 'fake',
  prompt: 'change',
  files: { 'src/a.py': 'old', 'src/b.py': 'read only', 'src/new.py': null },
  writePaths: ['src/a.py', 'src/new.py'],
  limits: { tokens: 100, toolCalls: 5 },
  ...overrides,
});

function fakeAdapter(run, { subscribe = true } = {}) {
  const adapter = {
    version: '0.2.2',
    createTool: cfg => cfg,
    Agent: class {
      constructor(options) {
        this.options = options;
        this.handlers = [];
        this.aborted = false;
        this.restored = null;
        adapter.lastAgent = this;
      }
      subscribe(fn) { this.handlers.push(fn); return () => { this.handlers = []; }; }
      emit(event) { for (const fn of this.handlers) fn(event); }
      abort() { this.aborted = true; }
      restore(messages) { this.restored = messages; }
      snapshot() { return { status: 'completed', messages: this.restored || [] }; }
      async run() {
        return run(this.options, event => this.emit(event));
      }
    },
    ...(subscribe ? {} : { Agent: class { constructor() {} async run() { return {}; } } }),
  };
  return adapter;
}

const usage = emit => emit({ type: 'usage-updated', usage: { inputTokens: 10, outputTokens: 5 } });
const invoke = (options, name, input) => options.tools.find(t => t.name === name).execute(input);
const completed = (options, text = 'done') => ({
  status: 'completed', outputText: text, iterations: 1,
  usage: { inputTokens: 10, outputTokens: 5 },
});

test('candidate edit uses the virtual workspace and a bounded allowlist', async () => {
  const result = await execute(request(), fakeAdapter(async (options, emit) => {
    usage(emit);
    assert.equal((await invoke(options, 'read_snapshot', { path: 'src/a.py' })).content, 'old');
    await invoke(options, 'write_candidate', { path: 'src/a.py', content: 'new' });
    return completed(options);
  }));
  assert.equal(result.status, 'CANDIDATE');
  assert.deepEqual(result.edits, { 'src/a.py': 'new' });
  assert.equal(result.usage.toolCalls, 2);
  assert.ok(result.usage.usageEvents >= 1);
  assert.equal(result.modelInfo.sdk, '0.2.2');
  assert.match(result.stateHash, /^[0-9a-f]{64}$/);
});

test('attempted unauthorized write rejects the whole result even if the model catches the error', async () => {
  const result = await execute(request(), fakeAdapter(async (options, emit) => {
    usage(emit);
    await invoke(options, 'write_candidate', { path: 'src/a.py', content: 'new' });
    await assert.rejects(invoke(options, 'write_candidate', { path: 'src/b.py', content: 'bad' }));
    return completed(options);
  }));
  assert.equal(result.status, 'REJECTED');
  assert.deepEqual(result.edits, {});
});

test('traversal read is rejected', async () => {
  const result = await execute(request(), fakeAdapter(async (options, emit) => {
    usage(emit);
    await assert.rejects(invoke(options, 'read_snapshot', { path: '../../secret' }));
    return completed(options);
  }));
  assert.equal(result.status, 'REJECTED');
});

test('tool budget exhaustion rejects the candidate', async () => {
  const result = await execute(request({ limits: { tokens: 100, toolCalls: 1 } }),
    fakeAdapter(async (options, emit) => {
      usage(emit);
      await invoke(options, 'list_snapshot', {});
      await assert.rejects(invoke(options, 'list_snapshot', {}));
      return completed(options);
    }));
  assert.equal(result.status, 'REJECTED');
});

test('reported token overrun rejects the candidate', async () => {
  const result = await execute(request({ limits: { tokens: 10, toolCalls: 5 } }),
    fakeAdapter(async (options, emit) => { usage(emit); return completed(options); }));
  assert.equal(result.status, 'REJECTED');
});

test('missing usage telemetry is NOT_EVALUATED', async () => {
  const result = await execute(request(), fakeAdapter(async () => ({ status: 'completed', outputText: 'success' })));
  assert.equal(result.status, 'NOT_EVALUATED');
});

test('a fresh invocation cannot inherit staged edits', async () => {
  const result = await execute(request(), fakeAdapter(async (options, emit) => {
    usage(emit);
    return completed(options);
  }));
  assert.deepEqual(result.edits, {});
  assert.equal(result.status, 'CANDIDATE');
});

test('an agent without subscribe is NOT_EVALUATED rather than silently trusted', async () => {
  const result = await execute(request(), fakeAdapter(async () => ({}), { subscribe: false }));
  assert.equal(result.status, 'NOT_EVALUATED');
});

test('bad protocol version throws instead of running', async () => {
  await assert.rejects(execute(request({ version: 2 }), fakeAdapter(async () => ({}))));
});

test('a write path missing from the snapshot is rejected before the model runs', async () => {
  let ran = false;
  await assert.rejects(execute(request({ writePaths: ['src/zzz.py'] }),
    fakeAdapter(async () => { ran = true; return {}; })));
  assert.equal(ran, false);
});

test('SESSION_RESUME restores the prior session and captures a new snapshot', async () => {
  const adapter = fakeAdapter(async (options, emit) => { usage(emit); return completed(options); });
  const result = await execute(request({
    context: { strategy: 'SESSION_RESUME', sessionId: 'sess-1', captureSession: true,
      messages: [{ role: 'user', content: 'prior private message' }] },
  }), adapter);
  assert.equal(result.status, 'CANDIDATE');
  assert.equal(adapter.lastAgent.restored.length, 1);
  assert.equal(result.sessionSnapshot.sessionId, 'sess-1');
  assert.equal(result.sessionSnapshot.messages.length, 1);
});

test('non-resume strategies reject session messages', async () => {
  await assert.rejects(execute(request({
    context: { strategy: 'FRESH_CONTEXT', messages: [{ role: 'user', content: 'leak' }] },
  }), fakeAdapter(async () => ({}))));
});

test('SESSION_RESUME without messages is rejected', async () => {
  await assert.rejects(execute(request({
    context: { strategy: 'SESSION_RESUME', sessionId: 's' },
  }), fakeAdapter(async () => ({}))));
});

test('request_decision produces DECISION_REQUIRED and suppresses edits', async () => {
  const result = await execute(request(), fakeAdapter(async (options, emit) => {
    usage(emit);
    await invoke(options, 'write_candidate', { path: 'src/a.py', content: 'new' });
    await invoke(options, 'request_decision', {
      decision_type: 'budget_increase', title: '预算', question: '是否提高预算？',
      options: ['同意', '拒绝'], recommended_option: '同意',
    });
    return completed(options);
  }));
  assert.equal(result.status, 'DECISION_REQUIRED');
  assert.deepEqual(result.edits, {});
  assert.equal(result.decisionRequests.length, 1);
  assert.equal(result.decisionRequests[0].decision_type, 'budget_increase');
  assert.equal(result.decisionRequests[0].recommended_option, 'opt1');
});

test('captureSession=false does not return a session snapshot', async () => {
  const result = await execute(request({
    context: { strategy: 'ARTIFACT_ONLY', captureSession: false },
  }), fakeAdapter(async (options, emit) => { usage(emit); return completed(options); }));
  assert.equal(result.status, 'CANDIDATE');
  assert.equal(result.sessionSnapshot, undefined);
});
