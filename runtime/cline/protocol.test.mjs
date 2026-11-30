import test from 'node:test';
import assert from 'node:assert/strict';
import {
  assertRelativePath, byteLength, makeResponse, MAX_FILE, STATUS, validateRequest, validateUsage,
} from './protocol.mjs';

const base = () => ({
  version: 1, taskId: 'T01', attemptId: 'a', provider: 'anthropic', model: 'm', prompt: 'p',
  files: { 'src/a.py': 'x' }, writePaths: ['src/a.py'], limits: { tokens: 10, toolCalls: 2 },
});

test('accepts a canonical request', () => {
  assert.equal(validateRequest(base()).taskId, 'T01');
});

test('rejects traversal, absolute, hidden, and separator paths', () => {
  for (const path of ['../a', 'a/../b', '/etc/passwd', 'a//b', 'a/.git/config', 'a\\b', 'C:foo', 'a/./b']) {
    assert.throws(() => assertRelativePath(path), path);
  }
  assert.equal(assertRelativePath('src/main.py'), undefined);
});

test('rejects oversized file content', () => {
  const request = base();
  request.files['src/a.py'] = 'x'.repeat(MAX_FILE + 1);
  assert.throws(() => validateRequest(request));
});

test('rejects duplicate write paths', () => {
  const request = base();
  request.writePaths = ['src/a.py', 'src/a.py'];
  assert.throws(() => validateRequest(request));
});

test('rejects zero budgets', () => {
  for (const bad of [{ tokens: 0, toolCalls: 1 }, { tokens: 1, toolCalls: 0 }]) {
    const request = base();
    request.limits = bad;
    assert.throws(() => validateRequest(request));
  }
});

test('rejects non-integer usage counters', () => {
  assert.throws(() => validateUsage({ inputTokens: 1.5, outputTokens: 0, usageEvents: 1, toolCalls: 0 }));
  assert.throws(() => validateUsage({ inputTokens: true, outputTokens: 0, usageEvents: 1, toolCalls: 0 }));
});

test('response envelope defaults to NOT_EVALUATED', () => {
  const response = makeResponse({});
  assert.equal(response.version, 1);
  assert.equal(response.status, STATUS.NOT_EVALUATED);
  assert.deepEqual(response.edits, {});
  assert.deepEqual(response.decisionRequests, []);
});

test('byteLength counts UTF-8 bytes', () => {
  assert.equal(byteLength('中'), 3);
});

test('SESSION_RESUME context requires sessionId and messages', () => {
  const request = base();
  request.context = { strategy: 'SESSION_RESUME', sessionId: 's', messages: [{ role: 'user', content: 'x' }] };
  assert.equal(validateRequest(request).context.strategy, 'SESSION_RESUME');
  assert.throws(() => validateRequest({ ...base(), context: { strategy: 'SESSION_RESUME', sessionId: 's' } }));
  assert.throws(() => validateRequest({ ...base(), context: { strategy: 'SESSION_RESUME', messages: [{ role: 'user', content: 'x' }] } }));
});

test('non-resume strategies reject session messages', () => {
  for (const strategy of ['ARTIFACT_ONLY', 'SELECTIVE_CONTEXT', 'FRESH_CONTEXT']) {
    assert.throws(() => validateRequest({
      ...base(), context: { strategy, messages: [{ role: 'user', content: 'x' }] },
    }));
  }
  assert.equal(validateRequest({ ...base(), context: { strategy: 'FRESH_CONTEXT', captureSession: false } }).context.strategy,
    'FRESH_CONTEXT');
});
