// Runs with plain Node (type stripping): node --test devices/vega/app/src/__tests__/
import assert from 'node:assert/strict';
import { test } from 'node:test';

import { DEFAULT_SCREEN, HackKitClient, applyCommand, applyCommands, shouldReport, type Command, type Fetch } from '../hackkit.ts';

const cmd = (action: string, params: Record<string, unknown> = {}, ts = 1): Command => ({ id: `c${ts}`, deviceId: 'firetv-1', action, params, ts });

test('say replaces the body and keeps it as spoken text', () => {
  const s = applyCommand(DEFAULT_SCREEN, cmd('say', { text: 'Hello judges' }), 5);
  assert.equal(s.body, 'Hello judges');
  assert.equal(s.spoken, 'Hello judges');
  assert.equal(s.updatedAt, 5);
});

test('show sets title, body, emoji, image and caps the list at 8', () => {
  const items = Array.from({ length: 12 }, (_, i) => `row ${i}`);
  const s = applyCommand(DEFAULT_SCREEN, cmd('show', { title: 'Verdict', text: 'Guilty', emoji: '⚖️', imageUrl: 'https://x/y.png', items }));
  assert.equal(s.title, 'Verdict');
  assert.equal(s.body, 'Guilty');
  assert.equal(s.emoji, '⚖️');
  assert.equal(s.imageUrl, 'https://x/y.png');
  assert.equal(s.items.length, 8);
});

test('theme accepts hex and named colors and ignores junk', () => {
  const s = applyCommand(DEFAULT_SCREEN, cmd('theme', { background: '#112233', accent: 'red' }));
  assert.equal(s.background, '#112233');
  assert.equal(s.accent, 'red');
  const bad = applyCommand(s, cmd('led', { color: 'url(javascript:1)' }));
  assert.equal(bad.background, '#112233');
});

test('unknown actions are still visible', () => {
  const s = applyCommand(DEFAULT_SCREEN, cmd('dance', { style: 'robot' }));
  assert.match(s.body, /dance/);
});

test('clear resets the screen', () => {
  const s = applyCommand(applyCommand(DEFAULT_SCREEN, cmd('say', { text: 'x' })), cmd('clear'));
  assert.equal(s.body, DEFAULT_SCREEN.body);
});

test('commands apply oldest first', () => {
  const s = applyCommands(DEFAULT_SCREEN, [cmd('say', { text: 'second' }, 2), cmd('say', { text: 'first' }, 1)]);
  assert.equal(s.body, 'second');
});

test('only released, reported keys are sent', () => {
  assert.equal(shouldReport('select', 1), true);
  assert.equal(shouldReport('select', 0), false);
  assert.equal(shouldReport('back', 1), false);
  assert.equal(shouldReport(undefined, 1), false);
});

test('client rejects plain http', () => {
  assert.throws(() => new HackKitClient('http://example.com', 'firetv-1', (async () => ({})) as unknown as Fetch));
});

test('client polls commands and posts events', async () => {
  const calls: Array<{ url: string; body?: string }> = [];
  const fake: Fetch = async (url, init) => {
    calls.push({ url, body: init?.body });
    const payload = url.includes('/commands') ? { commands: [cmd('say', { text: 'hi' })] } : { ok: true, reply: 'agent says hi' };
    return { ok: true, status: 200, json: async () => payload };
  };
  const c = new HackKitClient('https://api.example.com/', 'firetv-1', fake);
  const cmds = await c.pollCommands();
  assert.equal(cmds.length, 1);
  assert.equal(calls[0].url, 'https://api.example.com/commands?deviceId=firetv-1');
  const reply = await c.report('remote.press', { key: 'select' }, true);
  assert.equal(reply, 'agent says hi');
  assert.deepEqual(JSON.parse(calls[1].body!), { deviceId: 'firetv-1', kind: 'remote.press', data: { key: 'select' }, askAgent: true });
});

test('client surfaces HTTP errors', async () => {
  const fake: Fetch = async () => ({ ok: false, status: 500, json: async () => ({}) });
  await assert.rejects(new HackKitClient('https://a.b', 'firetv-1', fake).pollCommands(), /500/);
});
