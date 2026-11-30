// Thin, pinned adapter around @cline/sdk. All knowledge of the concrete SDK
// shape lives here so the worker policy code stays testable with a fake adapter.
//
// Real API surface verified against @cline/sdk 0.2.2 / @cline/core 0.2.2:
//   new Agent({ providerId, modelId, apiKey, baseUrl, headers, tools,
//               systemPrompt, maxIterations, modelOptions, ... })
//   agent.subscribe(listener) -> unsubscribe
//   agent.run(input) -> { status, iterations, outputText, usage, messages, error }
//   agent.abort(reason), agent.snapshot(), agent.restore(messages)
//   createTool({ name, description, inputSchema, execute })
// There is no `onEvent` config field and no `result.text`; the candidate patch
// that assumed those would not run against the real package.
import { readFileSync, realpathSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

export const PINNED_SDK_VERSION = '0.2.2';

export async function loadSdk() {
  return import('@cline/sdk');
}

export function sdkVersion() {
  try {
    const entry = fileURLToPath(import.meta.resolve('@cline/sdk'));
    const pkg = JSON.parse(readFileSync(join(dirname(entry), '..', 'package.json'), 'utf8'));
    return pkg.version || 'unknown';
  } catch {
    return 'unknown';
  }
}

export function inspect(sdk) {
  const probe = {
    sdkVersion: sdkVersion(),
    pinnedVersion: PINNED_SDK_VERSION,
    versionMatchesPin: sdkVersion() === PINNED_SDK_VERSION,
    hasAgent: typeof sdk.Agent === 'function',
    hasCreateTool: typeof sdk.createTool === 'function',
    agentMethods: typeof sdk.Agent === 'function'
      ? ['run', 'subscribe', 'abort', 'snapshot', 'restore']
        .filter(m => typeof sdk.Agent.prototype[m] === 'function')
      : [],
  };
  probe.capabilities = {
    toolCalling: probe.hasCreateTool,
    eventSubscription: probe.agentMethods.includes('subscribe'),
    abort: probe.agentMethods.includes('abort'),
    sessionSnapshot: probe.agentMethods.includes('snapshot'),
    sessionRestore: probe.agentMethods.includes('restore'),
  };
  return probe;
}

export function createAdapter(sdk) {
  if (!sdk || typeof sdk.Agent !== 'function' || typeof sdk.createTool !== 'function') {
    throw new Error('incompatible @cline/sdk: missing Agent/createTool');
  }
  return {
    createTool: sdk.createTool.bind(sdk),
    Agent: sdk.Agent,
    version: sdkVersion(),
  };
}

function isMain() {
  if (!process.argv[1]) return false;
  try {
    return realpathSync(process.argv[1]) === realpathSync(fileURLToPath(import.meta.url));
  } catch {
    return false;
  }
}

if (isMain() && process.argv.includes('--probe')) {
  try {
    const sdk = await loadSdk();
    process.stdout.write(JSON.stringify(inspect(sdk), null, 2) + '\n');
  } catch (error) {
    process.stderr.write(`probe failed (${error?.name || 'Error'})\n`);
    process.exitCode = 2;
  }
}
