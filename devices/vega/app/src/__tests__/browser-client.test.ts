// The browser files in web/dashboard/ (protocol.js and ghost-client.js) must agree with protocol.ts and behave as documented.
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';

import { parseMessage as parseTs } from '../protocol.ts';

const require = createRequire(import.meta.url);
const P = require('../../../../../web/dashboard/protocol.js');
const { start } = require('../../../../../web/dashboard/ghost-client.js');

const samplesDir = fileURLToPath(new URL('../../../../../contracts/ws/', import.meta.url));
const samples = readdirSync(samplesDir)
  .filter((name) => name.endsWith('.json'))
  .map((name) => ({ name, value: JSON.parse(readFileSync(samplesDir + name, 'utf8')) }));
const sample = (name: string) => structuredClone(samples.find((s) => s.name === name)!.value);

// ---- the parser agrees with protocol.ts --------------------------------------------------------

test('every sample parses in the browser parser', () => {
  for (const s of samples) assert.equal(P.parseMessage(s.value).ok, true, s.name);
});

test('the browser parser and protocol.ts agree on valid and invalid messages', () => {
  const talk = () => sample('ghost-talk.json');
  const withParams = (changes: Record<string, unknown>) => ({ ...talk(), params: { ...talk().params, ...changes } });
  const cases: unknown[] = [
    ...samples.map((s) => s.value),
    'not json {', 42, null, [], '{"v":1}',
    { ...talk(), v: 2 }, { ...talk(), id: 'x' }, { ...talk(), action: 'dance' }, { ...talk(), params: 'nope' },
    withParams({ state: 'shout' }), withParams({ ghostId: 'Bad Id' }), withParams({ imageUrl: 'ghosts/x.png' }),
    withParams({ audioUrl: 'file:///a.mp3' }), withParams({ listenMs: 10 }), withParams({ voice: 'Amy' }),
    withParams({ audioUrl: 'https://b.s3.amazonaws.com/a.mp3?X-Amz-Security-Token=' + 'A'.repeat(2400) }),
    withParams({ audioUrl: 'https://a.example/' + 'A'.repeat(5000) }),
    withParams({ voice: { rate: 5 } }), withParams({ voice: { locale: 'english' } }), withParams({ futureField: 1 }),
    { ...talk(), action: 'nudge_cursor', params: { durationMs: 100 } },
    { ...talk(), action: 'policy', params: { decision: 'MAYBE', tool: 't', rule: 'r', requestId: 'q' } },
    { ...talk(), action: 'theme', params: {} },
    { ...talk(), action: 'clear', params: { x: 1 } },
  ];
  for (const item of cases) {
    const a = parseTs(item);
    const b = P.parseMessage(item);
    assert.equal(b.ok, a.ok, JSON.stringify(item));
    if (!a.ok) assert.equal(b.error, a.error, JSON.stringify(item));
  }
});

test('the browser timing helpers match the documented defaults', () => {
  assert.equal(P.talkHoldMs({ durationMs: 4000 }), 4000);
  assert.equal(P.talkHoldMs({ text: 'short line' }), 2000);
  assert.equal(P.talkHoldMs({ text: Array(200).fill('word').join(' ') }), 30000);
  assert.equal(P.listenMs({}), 45000);
  assert.equal(P.policyHoldMs({}), 6000);
  assert.equal(P.isStale({ ts: 1000 }, 1000 + 121_000), true);
  assert.equal(P.isStale({ ts: 1000 }, 1000 + 119_000), false);
  assert.equal(P.resolveAsset('/ghosts/x.png', 'https://cdn.example.com/'), 'https://cdn.example.com/ghosts/x.png');
});

// ---- the polling client --------------------------------------------------------------------------

const NOW = sample('clear.json').ts + 1000; // just after the samples were made
const fakeFetch = (batches: unknown[][], log: { url: string; init?: any }[] = []) => {
  let call = 0;
  return async (url: string, init?: any) => {
    log.push({ url, init });
    if (init?.method === 'POST') return { ok: true, json: async () => ({}) };
    const commands = batches[Math.min(call++, batches.length - 1)];
    return { ok: true, json: async () => ({ commands }) };
  };
};
const make = (batches: unknown[][], extra: Record<string, unknown> = {}) => {
  const got: any[] = [];
  const dropped: string[] = [];
  const statuses: string[] = [];
  const log: { url: string; init?: any }[] = [];
  const client = start({
    api: 'https://api.example.com/',
    deviceId: 'firetv-1',
    fetch: fakeFetch(batches, log),
    now: () => NOW,
    autostart: false,
    onMessage: (m: any) => got.push(m),
    onDropped: (reason: string) => dropped.push(reason),
    onStatus: (s: string) => statuses.push(s),
    ...extra,
  });
  return { client, got, dropped, statuses, log };
};

test('the client polls the right URL, with the device id', async () => {
  const { client, log } = make([[]]);
  await client.pollOnce();
  assert.equal(log[0].url, 'https://api.example.com/commands?deviceId=firetv-1');
});

test('messages are handed over in ts and seq order, whatever order the API returned them', async () => {
  const [a, b, c] = ['ghost-appear.json', 'ghost-talk.json', 'ghost-idle.json'].map(sample);
  const { client, got } = make([[c, a, b]]);
  assert.equal(await client.pollOnce(), 3);
  assert.deepEqual(got.map((m) => m.id), [a.id, b.id, c.id]);
});

test('a message that comes again is handed over only once', async () => {
  const talk = sample('ghost-talk.json');
  const { client, got, dropped } = make([[talk], [talk]]);
  await client.pollOnce();
  await client.pollOnce();
  assert.equal(got.length, 1);
  assert.deepEqual(dropped, ['duplicate']);
});

test('invalid, stale and other-device messages are dropped with a reason, and the good ones still play', async () => {
  const good = sample('ghost-talk.json');
  const stale = { ...sample('ghost-idle.json'), ts: NOW - 130_000 };
  const other = { ...sample('ghost-leave.json'), deviceId: 'firetv-2' };
  const bad = { ...sample('flicker.json'), params: { durationMs: 1 } };
  const { client, got, dropped } = make([[bad, stale, other, good]]);
  await client.pollOnce();
  assert.deepEqual(got.map((m) => m.id), [good.id]);
  assert.equal(dropped.length, 3);
  assert.ok(dropped.includes('stale') && dropped.includes('another device'));
});

test('extra queue fields on a polled command (pk, sk, ttl) do not matter', async () => {
  const polled = { ...sample('theme.json'), pk: 'commands#firetv-1', sk: '0001796000000500#4c956182', ttl: 1796000120 };
  const { client, got } = make([[polled]]);
  await client.pollOnce();
  assert.equal(got.length, 1);
});

test('the status is live after a good poll and offline after a failure, and polling carries on', async () => {
  let fail = true;
  const got: any[] = [];
  const statuses: string[] = [];
  const client = start({
    api: 'https://api.example.com',
    fetch: async () => {
      if (fail) throw new Error('network down');
      return { ok: true, json: async () => ({ commands: [sample('clear.json')] }) };
    },
    now: () => NOW,
    autostart: false,
    onMessage: (m: any) => got.push(m),
    onStatus: (s: string) => statuses.push(s),
  });
  assert.equal(await client.pollOnce(), 0);
  fail = false;
  assert.equal(await client.pollOnce(), 1);
  assert.deepEqual(statuses, ['offline', 'live']);
});

test('a key press is reported as remote.press and never asks the agent anything', async () => {
  const { client, log } = make([[]]);
  assert.equal(await client.reportKey('select'), true);
  const post = log.find((l) => l.init?.method === 'POST')!;
  assert.equal(post.url, 'https://api.example.com/events');
  const body = JSON.parse(post.init.body);
  assert.deepEqual(body, { deviceId: 'firetv-1', kind: 'remote.press', data: { key: 'select' } });
  assert.equal('askAgent' in body, false);
});

test('browser protocol.js accepts a real-length S3 presigned audioUrl, like protocol.ts', () => {
  const m = sample('ghost-talk.json');
  m.params.audioUrl = 'https://bucket.s3.amazonaws.com/audio/x.mp3?X-Amz-Security-Token=' + 'A'.repeat(1300);
  assert.equal(P.parseMessage(m).ok, true);
  assert.equal(parseTs(m).ok, true);
});
