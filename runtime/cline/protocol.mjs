// Versioned JSONL control protocol shared by the Python controller and the
// Node worker. The worker is a pure function of the request: it never reads
// ambient configuration, ambient credentials, or the repository.
export const PROTOCOL_VERSION = 1;
export const MAX_FILE = 256 * 1024;
export const MAX_REQUEST = 4 * 1024 * 1024;

export const CONTEXT_STRATEGIES = Object.freeze([
  'ARTIFACT_ONLY', 'SESSION_RESUME', 'SELECTIVE_CONTEXT', 'FRESH_CONTEXT',
]);

export const STATUS = Object.freeze({
  CANDIDATE: 'CANDIDATE',
  REJECTED: 'REJECTED',
  NOT_EVALUATED: 'NOT_EVALUATED',
  DECISION_REQUIRED: 'DECISION_REQUIRED',
});

export class ProtocolError extends Error {
  constructor(message) {
    super(message);
    this.name = 'ProtocolError';
  }
}

export const byteLength = value => Buffer.byteLength(value, 'utf8');

export function assert(ok, message) {
  if (!ok) throw new ProtocolError(message);
}

const isObject = v => v !== null && typeof v === 'object' && !Array.isArray(v);
const isSafeNonNegativeInt = v => Number.isSafeInteger(v) && v >= 0;

// A worker-side path check. The controller performs the authoritative business
// policy (write_set, protected directories). This is defense in depth so a
// malformed or compromised controller cannot smuggle traversal into the worker.
export function assertRelativePath(path) {
  assert(typeof path === 'string' && path.length > 0, 'bad path');
  assert(!path.includes('\\') && !path.includes('\0') && !path.includes(':'), 'bad path characters');
  const parts = path.split('/');
  assert(!parts.some(p => p === '' || p === '.' || p === '..'), 'non-canonical path');
  assert(!parts.some(p => p.startsWith('.')), 'hidden path prohibited');
  assert(!path.startsWith('/'), 'absolute path prohibited');
}

export function validateRequest(request) {
  assert(isObject(request), 'request must be an object');
  assert(request.version === PROTOCOL_VERSION, 'unsupported protocol version');
  for (const key of ['taskId', 'attemptId']) {
    assert(typeof request[key] === 'string' && request[key].length > 0 && request[key].length <= 128,
      `bad ${key}`);
  }
  assert(typeof request.provider === 'string' && request.provider.length > 0, 'bad provider');
  assert(typeof request.model === 'string' && request.model.length > 0, 'bad model');
  assert(typeof request.prompt === 'string' && request.prompt.length > 0, 'bad prompt');
  assert(byteLength(request.prompt) <= MAX_REQUEST, 'prompt too large');

  const files = request.files;
  assert(isObject(files), 'bad file manifest');
  assert(Object.keys(files).length <= 512, 'file manifest too large');
  for (const [path, content] of Object.entries(files)) {
    assertRelativePath(path);
    assert(content === null ||
      (typeof content === 'string' && byteLength(content) <= MAX_FILE && !content.includes('\0')),
      `bad file content: ${path}`);
  }

  assert(Array.isArray(request.writePaths), 'bad writePaths');
  const writable = new Set(request.writePaths);
  assert(writable.size === request.writePaths.length, 'duplicate write path');
  for (const path of writable) {
    assertRelativePath(path);
    assert(Object.prototype.hasOwnProperty.call(files, path), 'write path missing from snapshot');
  }

  const limits = request.limits;
  assert(isObject(limits), 'bad limits');
  for (const name of ['tokens', 'toolCalls']) {
    assert(Number.isSafeInteger(limits[name]) && limits[name] > 0, `bad ${name} budget`);
  }
  if (limits.iterations !== undefined) {
    assert(Number.isSafeInteger(limits.iterations) && limits.iterations > 0, 'bad iterations budget');
  }
  if (limits.timeoutMs !== undefined) {
    assert(Number.isSafeInteger(limits.timeoutMs) && limits.timeoutMs > 0, 'bad timeout');
  }
  if (request.modelOptions !== undefined) assert(isObject(request.modelOptions), 'bad modelOptions');

  if (request.context !== undefined) {
    const context = request.context;
    assert(isObject(context), 'bad context');
    assert(CONTEXT_STRATEGIES.includes(context.strategy), 'bad context strategy');
    if (context.captureSession !== undefined) {
      assert(typeof context.captureSession === 'boolean', 'bad captureSession');
    }
    if (context.strategy === 'SESSION_RESUME') {
      assert(typeof context.sessionId === 'string' && context.sessionId.length > 0,
        'SESSION_RESUME requires sessionId');
      assert(Array.isArray(context.messages) && context.messages.length > 0,
        'SESSION_RESUME requires messages');
      assert(context.messages.length <= 200, 'too many session messages');
    } else {
      assert(!Array.isArray(context.messages) || context.messages.length === 0,
        'session messages are only allowed for SESSION_RESUME');
    }
  }
  return request;
}

export function validateUsage(usage) {
  assert(isObject(usage), 'bad usage');
  for (const key of ['inputTokens', 'outputTokens', 'usageEvents', 'toolCalls']) {
    assert(isSafeNonNegativeInt(usage[key]), `bad usage.${key}`);
  }
  for (const key of ['cacheReadTokens', 'cacheWriteTokens', 'reasoningTokenCount']) {
    if (usage[key] !== undefined) assert(isSafeNonNegativeInt(usage[key]), `bad usage.${key}`);
  }
  return usage;
}

export function validateDecisionRequests(list) {
  assert(Array.isArray(list), 'bad decisionRequests');
  assert(list.length <= 10, 'too many decision requests');
  for (const row of list) {
    assert(isObject(row), 'bad decision request');
    for (const key of ['decision_type', 'title', 'question']) {
      assert(typeof row[key] === 'string' && row[key].length > 0 && row[key].length <= 512,
        `bad decision request.${key}`);
    }
    if (row.options !== undefined) {
      assert(Array.isArray(row.options), 'bad decision request.options');
      for (const opt of row.options) assert(isObject(opt) && typeof opt.option_id === 'string',
        'bad decision option');
    }
  }
  return list;
}

export function makeResponse(fields) {
  return {
    version: PROTOCOL_VERSION,
    status: STATUS.NOT_EVALUATED,
    reason: '',
    edits: {},
    text: '',
    usage: {
      inputTokens: 0, outputTokens: 0, cacheReadTokens: 0, cacheWriteTokens: 0,
      reasoningTokenCount: 0, usageEvents: 0, toolCalls: 0, totalCost: 0,
    },
    events: [],
    modelInfo: {},
    decisionRequests: [],
    ...fields,
  };
}
