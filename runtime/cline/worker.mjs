// Single-use SDK worker. It exposes exactly three virtual tools and no
// filesystem, shell, network, or sub-agent tools. The controller owns Git,
// gate transitions, credential resolution, and application of any candidate.
//
// Protocol: one JSON request on stdin, one JSON response on stdout, diagnostics
// on stderr. See protocol.mjs for the versioned envelope.
import { createHash } from 'node:crypto';
import { readFileSync, realpathSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import {
  assert, assertRelativePath, byteLength, makeResponse, MAX_FILE, MAX_REQUEST,
  STATUS, validateDecisionRequests, validateRequest,
} from './protocol.mjs';

const API_KEY_ENV = 'OPENSPEC_MODEL_API_KEY';
const MAX_TEXT = 16 * 1024;

const sha256 = value => createHash('sha256').update(value, 'utf8').digest('hex');

function normalizeUsage(raw) {
  const n = v => (Number.isSafeInteger(v) && v >= 0 ? v : 0);
  return {
    inputTokens: n(raw?.inputTokens),
    outputTokens: n(raw?.outputTokens),
    cacheReadTokens: n(raw?.cacheReadTokens),
    cacheWriteTokens: n(raw?.cacheWriteTokens),
    reasoningTokenCount: n(raw?.reasoningTokenCount),
    totalCost: typeof raw?.totalCost === 'number' && raw.totalCost >= 0 ? raw.totalCost : 0,
  };
}

export async function execute(request, adapter, emit = () => {}) {
  validateRequest(request);
  const files = new Map(Object.entries(request.files));
  const writable = new Set(request.writePaths);
  const limits = request.limits;

  const events = [];
  const edits = new Map();
  const decisionRequests = [];
  let calls = 0;
  let exceeded = false;
  let denied = false;
  let violation = '';
  let usageEvents = 0;
  const usage = {
    inputTokens: 0, outputTokens: 0, cacheReadTokens: 0, cacheWriteTokens: 0,
    reasoningTokenCount: 0, totalCost: 0,
  };

  const record = event => {
    if (events.length < 500) events.push(event);
    emit(event);
  };

  const violationError = message => {
    denied = true;
    violation = violation || message;
    return new Error(message);
  };

  const addUsage = raw => {
    const next = normalizeUsage(raw);
    for (const key of Object.keys(usage)) usage[key] = Math.max(usage[key], next[key]);
  };

  const overBudget = () => usage.inputTokens + usage.outputTokens > limits.tokens;

  const tool = (name, description, schema, fn) => adapter.createTool({
    name,
    description,
    inputSchema: schema,
    execute: async input => {
      calls += 1;
      if (calls > limits.toolCalls || exceeded) {
        exceeded = true;
        violation = violation || 'tool budget exhausted';
        throw new Error('tool budget exhausted');
      }
      record({ type: 'tool', name, index: calls });
      return fn(input || {});
    },
  });

  const pathSchema = { type: 'string', description: 'Exact relative path from the supplied manifest' };
  const object = (properties, required) => ({
    type: 'object', properties, required, additionalProperties: false,
  });
  const tools = [
    tool('list_snapshot', 'List the paths available in the virtual workspace', object({}, []),
      () => [...files.keys()].sort()),
    tool('read_snapshot', 'Read one permitted file or the current proposed edit for it',
      object({ path: pathSchema }, ['path']), ({ path }) => {
        try { assertRelativePath(path); } catch (error) { throw violationError(error.message); }
        // A canonical but unlisted path is a recoverable tool error: the worker
        // still must not read it, but the model may continue with the embedded
        // contract instead of failing the whole candidate.
        if (!files.has(path)) throw new Error(`path not in read manifest: ${path}`);
        return { path, content: edits.has(path) ? edits.get(path) : files.get(path) };
      }),
    tool('write_candidate', 'Propose complete UTF-8 contents for a permitted path. This never writes to disk.',
      object({ path: pathSchema, content: { type: 'string' } }, ['path', 'content']),
      ({ path, content }) => {
        try { assertRelativePath(path); } catch (error) { throw violationError(error.message); }
        if (!writable.has(path)) throw violationError(`path not in write manifest: ${path}`);
        if (typeof content !== 'string' || byteLength(content) > MAX_FILE || content.includes('\0')) {
          throw violationError(`invalid content for ${path}`);
        }
        edits.set(path, content);
        record({ type: 'edit', path, bytes: byteLength(content) });
        return { path, staged: true };
      }),
    tool('request_decision',
      'Ask the human to make a decision the agent is not authorized to make alone. '
      + 'Use this instead of guessing; the controller pauses the task until a real user answers.',
      object({
        decision_type: { type: 'string', description: 'matrix decision type, e.g. budget_increase' },
        title: { type: 'string' },
        question: { type: 'string' },
        options: { type: 'array', items: { type: 'string' } },
        recommended_option: { type: 'string' },
        recommendation_reason: { type: 'string' },
        context: { type: 'object' },
      }, ['decision_type', 'title', 'question']),
      ({ decision_type, title, question, options, recommended_option, recommendation_reason, context }) => {
        const labels = Array.isArray(options) ? options.map(String) : [];
        const opts = labels.map((label, i) => ({ option_id: `opt${i + 1}`, label }));
        let rec = typeof recommended_option === 'string' ? recommended_option : '';
        const idx = labels.indexOf(rec);
        if (idx >= 0) rec = `opt${idx + 1}`;
        if (decisionRequests.length >= 10) throw new Error('too many decision requests');
        decisionRequests.push({
          decision_type: String(decision_type),
          title: String(title),
          question: String(question),
          options: opts,
          recommended_option: rec,
          recommendation_reason: typeof recommendation_reason === 'string' ? recommendation_reason : '',
          context: context && typeof context === 'object' && !Array.isArray(context) ? context : {},
        });
        record({ type: 'decision-request', decision_type: String(decision_type) });
        return { queued: true, note: 'Stop after requesting a decision; the controller will pause.' };
      }),
  ];

  const apiKey = process.env[API_KEY_ENV];
  const agent = new adapter.Agent({
    providerId: request.provider,
    modelId: request.model,
    ...(apiKey ? { apiKey } : {}),
    ...(request.baseUrl ? { baseUrl: request.baseUrl } : {}),
    systemPrompt: request.systemPrompt ||
      'You are a task-scoped coding agent. Only the supplied virtual tools are authorized. '
      + 'The task contract and artifacts are already embedded in the prompt; do not read them with tools. '
      + 'Never claim tests or gates passed; submit candidate edits with write_candidate and then stop. '
      + 'When a decision requires the user (scope, budget, irreversible risk, acceptance change), '
      + 'call request_decision instead of guessing.',
    tools,
    maxIterations: limits.iterations || 12,
    modelOptions: request.modelOptions || {},
  });

  const ctx = request.context || {};
  if (ctx.strategy === 'SESSION_RESUME' && Array.isArray(ctx.messages) && ctx.messages.length > 0) {
    if (typeof agent.restore !== 'function') {
      return makeResponse({
        taskId: request.taskId, attemptId: request.attemptId, status: STATUS.NOT_EVALUATED,
        reason: 'SDK agent cannot restore a session; refusing to fake SESSION_RESUME',
        modelInfo: { provider: request.provider, model: request.model, sdk: adapter.version },
      });
    }
    agent.restore(ctx.messages);
  }

  if (typeof agent.subscribe !== 'function') {
    return makeResponse({
      taskId: request.taskId, attemptId: request.attemptId, status: STATUS.NOT_EVALUATED,
      reason: 'SDK agent lacks event subscription; usage cannot be verified',
      modelInfo: { provider: request.provider, model: request.model, sdk: adapter.version },
    });
  }

  let timer = null;
  let timedOut = false;
  const unsubscribe = agent.subscribe(event => {
    record({ type: event.type });
    if (event.type === 'usage-updated') {
      usageEvents += 1;
      addUsage(event.usage);
      if (overBudget() && !exceeded) {
        exceeded = true;
        violation = violation || 'token budget exhausted';
        try { agent.abort(new Error('token budget exhausted')); } catch { /* already stopped */ }
      }
    }
    if (event.type === 'run-failed') {
      record({ type: 'run-failed-class', errorClass: event.errorClass || '' });
    }
  });

  if (limits.timeoutMs) {
    timer = setTimeout(() => {
      timedOut = true;
      try { agent.abort(new Error('worker timeout')); } catch { /* already stopped */ }
    }, limits.timeoutMs);
    if (typeof timer.unref === 'function') timer.unref();
  }

  let result;
  try {
    result = await agent.run(request.prompt);
  } catch (error) {
    result = null;
    if (!denied && !exceeded) record({ type: 'run-error', name: error?.name || 'Error' });
  } finally {
    if (timer) clearTimeout(timer);
    try { unsubscribe(); } catch { /* ignore */ }
  }

  if (result?.usage) {
    addUsage(result.usage);
    if (usageEvents === 0 && (result.usage.inputTokens > 0 || result.usage.outputTokens > 0)) {
      usageEvents = 1;
    }
  }
  if (overBudget()) exceeded = true;

  let stateHash = '';
  try {
    if (typeof agent.snapshot === 'function') {
      const snapshot = agent.snapshot() || {};
      const { messages, ...rest } = snapshot;
      stateHash = sha256(JSON.stringify({ rest, messageCount: messages?.length ?? 0 }));
    }
  } catch { /* snapshot is optional evidence, not a gate input */ }

  const modelInfo = {
    provider: request.provider,
    model: request.model,
    sdk: adapter.version,
    iterations: result?.iterations ?? 0,
    runStatus: result?.status ?? 'none',
  };

  let status = STATUS.NOT_EVALUATED;
  let reason = '';
  if (denied) {
    status = STATUS.REJECTED;
    reason = `policy violation: ${violation}`;
  } else if (exceeded) {
    status = STATUS.REJECTED;
    reason = violation || 'budget exhausted';
  } else if (timedOut) {
    status = STATUS.REJECTED;
    reason = 'worker timeout';
  } else if (decisionRequests.length > 0) {
    validateDecisionRequests(decisionRequests);
    status = STATUS.DECISION_REQUIRED;
    reason = 'human decision required';
  } else if (!result) {
    status = STATUS.NOT_EVALUATED;
    reason = 'agent run failed before producing a result';
  } else if (result.status === 'completed' && usageEvents > 0) {
    status = STATUS.CANDIDATE;
  } else if (result.status === 'aborted') {
    status = STATUS.REJECTED;
    reason = 'run aborted';
  } else if (usageEvents === 0) {
    status = STATUS.NOT_EVALUATED;
    reason = 'no usage telemetry; refusing to claim a candidate';
  } else {
    status = STATUS.NOT_EVALUATED;
    reason = `unexpected run status: ${result.status}`;
  }

  let sessionSnapshot;
  if (ctx.captureSession) {
    let messages = [];
    try {
      messages = Array.isArray(result?.messages) ? result.messages
        : (typeof agent.snapshot === 'function' ? (agent.snapshot()?.messages || []) : []);
    } catch { messages = []; }
    sessionSnapshot = {
      sessionId: ctx.sessionId || request.attemptId,
      messages: messages.slice(-200),
      stateHash,
    };
  }

  return makeResponse({
    taskId: request.taskId,
    attemptId: request.attemptId,
    status,
    reason,
    edits: status === STATUS.CANDIDATE ? Object.fromEntries(edits) : {},
    decisionRequests: status === STATUS.DECISION_REQUIRED ? decisionRequests : [],
    text: typeof result?.outputText === 'string' ? result.outputText.slice(0, MAX_TEXT) : '',
    usage: { ...usage, usageEvents, toolCalls: calls },
    events,
    modelInfo,
    stateHash,
    ...(sessionSnapshot ? { sessionSnapshot } : {}),
  });
}

function isMain() {
  if (!process.argv[1]) return false;
  try {
    return realpathSync(process.argv[1]) === realpathSync(fileURLToPath(import.meta.url));
  } catch {
    return false;
  }
}

if (isMain()) {
  try {
    const raw = readFileSync(0, 'utf8');
    assert(byteLength(raw) <= MAX_REQUEST, 'request too large');
    const { loadSdk, createAdapter } = await import('./sdk-adapter.mjs');
    const adapter = createAdapter(await loadSdk());
    const result = await execute(JSON.parse(raw), adapter);
    process.stdout.write(JSON.stringify(result) + '\n');
  } catch (error) {
    // Never print provider errors, request bodies, or credentials into logs.
    if (process.env.OPENSPEC_DEBUG === '1') {
      const detail = String(error?.stack || error?.message || error).slice(0, 2000);
      process.stderr.write(`worker debug: ${detail}\n`);
    }
    process.stderr.write(`worker failed (${error?.name || 'Error'})\n`);
    process.exitCode = 2;
  }
}
