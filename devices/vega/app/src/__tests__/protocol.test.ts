// Runs with plain Node (type stripping): node --test devices/vega/app/src/__tests__/
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';

import { ACTIONS, Deduper, compareMessages, isStale, listenMs, parseMessage, policyHoldMs, resolveAsset, talkHoldMs } from '../protocol.ts';

// The same samples the Python side is tested against.
const samplesDir = fileURLToPath(new URL('../../../../../contracts/ws/', import.meta.url));
const samples = readdirSync(samplesDir)
  .filter((name) => name.endsWith('.json'))
  .map((name) => ({ name, text: readFileSync(samplesDir + name, 'utf8') }));

test('there is a sample for every action', () => {
  const actions = new Set(samples.map((s) => JSON.parse(s.text).action));
  assert.deepEqual([...actions].sort(), [...ACTIONS].sort());
});

for (const sample of samples) {
  test(`sample ${sample.name} parses, as a string frame and as an object`, () => {
    assert.equal(parseMessage(sample.text).ok, true);
    assert.equal(parseMessage(JSON.parse(sample.text)).ok, true);
  });
}

const base = () => JSON.parse(samples.find((s) => s.name === 'ghost-talk.json')!.text);
const withParams = (changes: Record<string, unknown>) => ({ ...base(), params: { ...base().params, ...changes } });

test('bad messages are dropped with a reason, and never throw', () => {
  const bad: unknown[] = [
    'not json {',
    42,
    null,
    [],
    { ...base(), v: 2 },
    { ...base(), id: 'x' },
    { ...base(), action: 'dance' },
    { ...base(), params: 'nope' },
    { ...base(), ts: 'now' },
    withParams({ state: 'shout' }),
    withParams({ ghostId: 'Bad Id' }),
    withParams({ imageUrl: 'ghosts/x.png' }),
    withParams({ audioUrl: 'file:///a.mp3' }),
    withParams({ listenMs: 10 }),
    withParams({ voice: 'Amy' }),
    withParams({ voice: { rate: 5 } }),
    withParams({ voice: { pitch: true } }),
    withParams({ voice: { locale: 'english' } }),
    { ...base(), action: 'nudge_cursor', params: { durationMs: 100 } },
    { ...base(), action: 'flicker', params: { durationMs: 99999 } },
    { ...base(), action: 'policy', params: { decision: 'MAYBE', tool: 't', rule: 'r', requestId: 'q' } },
    { ...base(), action: 'theme', params: {} },
    { ...base(), action: 'clear', params: { x: 1 } },
  ];
  for (const item of bad) {
    const result = parseMessage(item);
    assert.equal(result.ok, false, JSON.stringify(item));
    if (!result.ok) assert.ok(result.error.length > 0);
  }
});

test('talk and appear need their fields', () => {
  const noText = base();
  delete noText.params.text;
  assert.equal(parseMessage(noText).ok, false);
  const noImage = JSON.parse(samples.find((s) => s.name === 'ghost-appear.json')!.text);
  delete noImage.params.imageUrl;
  assert.equal(parseMessage(noImage).ok, false);
});

test('an unknown extra param is ignored, not an error', () => {
  assert.equal(parseMessage(withParams({ futureField: 'ok' })).ok, true);
});

test('messages sort by ts, then seq, then id', () => {
  const a = { ts: 5, seq: 2, id: 'bbbbbbbb' };
  const b = { ts: 5, seq: 1, id: 'cccccccc' };
  const c = { ts: 4, seq: 9, id: 'dddddddd' };
  const d = { ts: 5, id: 'aaaaaaaa' };
  assert.deepEqual([a, b, c, d].sort(compareMessages), [c, d, b, a]);
});

test('the deduper lets an id through once, and forgets the oldest past its limit', () => {
  const deduper = new Deduper(2);
  assert.equal(deduper.firstTime('one'), true);
  assert.equal(deduper.firstTime('one'), false);
  assert.equal(deduper.firstTime('two'), true);
  assert.equal(deduper.firstTime('three'), true);
  assert.equal(deduper.firstTime('one'), true);
});

test('talk hold time: durationMs, else 400 ms a word with a 2 s floor and a 30 s cap', () => {
  assert.equal(talkHoldMs({ durationMs: 4000 }), 4000);
  assert.equal(talkHoldMs({ text: 'short line' }), 2000);
  assert.equal(talkHoldMs({ text: Array(10).fill('word').join(' ') }), 4000);
  assert.equal(talkHoldMs({ text: Array(200).fill('word').join(' ') }), 30000);
});

test('defaults for listening and policy cards', () => {
  assert.equal(listenMs({}), 45000);
  assert.equal(listenMs({ listenMs: 10000 }), 10000);
  assert.equal(policyHoldMs({}), 6000);
});

test('asset paths resolve against the base, and absolute URLs pass through', () => {
  assert.equal(resolveAsset('/ghosts/x.png', 'https://cdn.example.com/'), 'https://cdn.example.com/ghosts/x.png');
  assert.equal(resolveAsset('https://other.example.com/x.png', 'https://cdn.example.com'), 'https://other.example.com/x.png');
});

test('a message older than two minutes is stale, a fresh one is not', () => {
  assert.equal(isStale({ ts: 1_000_000 }, 1_000_000 + 119_000), false);
  assert.equal(isStale({ ts: 1_000_000 }, 1_000_000 + 121_000), true);
  assert.equal(isStale({ ts: 1_000_000 }, 1_000_000 + 10_000, 5_000), true);
});

test('a long presigned audio URL parses, one over the limit does not', () => {
  const talk = JSON.parse(samples.find((s) => s.name === 'ghost-talk.json')!.text);
  const withAudio = (audioUrl: string) => ({ ...talk, params: { ...talk.params, audioUrl } });
  assert.equal(parseMessage(withAudio('https://bucket.s3.amazonaws.com/a.mp3?X-Amz-Security-Token=' + 'A'.repeat(2400))).ok, true);
  assert.equal(parseMessage(withAudio('https://a.example/' + 'A'.repeat(5000))).ok, false);
});
