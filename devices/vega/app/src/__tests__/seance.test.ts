// The simulated séance (web/dashboard/seance-cues.js): every scripted command is valid, cues fire in order only,
// and no ghost says the next scene's cue (the Bee can hear the TV).
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
const P = require('../../../../../web/dashboard/protocol.js');
const C = require('../../../../../web/dashboard/seance-cues.js');
const LOCAL = new Set(['wait', 'card', 'diagram', 'banner']); // page-only steps, never sent over the wire

test('every scripted protocol step passes the locked contract', () => {
  for (const scene of C.SCENES) {
    scene.steps.forEach((step: { action: string; params: object }, n: number) => {
      if (LOCAL.has(step.action)) return;
      const msg = { v: 1, id: `seance-${scene.id}-${n}`, ts: 1, deviceId: 'firetv-1', ...step };
      const r = P.parseMessage(msg);
      assert.equal(r.ok, true, `${scene.id} step ${n}: ${r.error}`);
    });
  }
});

test('ghost lines stay short enough for the TV and the safety rule (25 words)', () => {
  for (const scene of C.SCENES) for (const line of C.spokenLines(scene)) assert.ok(line.split(/\s+/).length <= 25, line);
});

test('no ghost line, and no other cue in the same scene, contains the next scene cue', () => {
  for (let i = 0; i + 1 < C.SCENES.length; i++) {
    const next = C.SCENES[i + 1];
    for (const line of C.spokenLines(C.SCENES[i])) assert.equal(C.heard(line, next.cues), false, `${C.SCENES[i].id}: "${line}" fires ${next.id}`);
  }
});

test('every scene after the first has at least one cue, and cues are not shared between scenes', () => {
  const seen = new Map<string, string>();
  for (const scene of C.SCENES.slice(1)) {
    assert.ok(scene.cues.length > 0, scene.id);
    for (const cue of scene.cues) {
      assert.ok(!seen.has(cue), `${cue} used by ${seen.get(cue)} and ${scene.id}`);
      seen.set(cue, scene.id);
    }
  }
});

test('Ahmed\'s real lines fire each scene in order', () => {
  let t = 0;
  const moves: string[] = [];
  const show = C.createShow({ now: () => t, onScene: (s: { id: string }) => moves.push(s.id) });
  show.reset();
  const lines = [
    'Fair warning: the ghosts are on a tight schedule today, so tonight\'s séance is a simulation.',
    'Imagine game night where the TV plays back. That\'s Ghost Channels.',
    'I call upon the ghosts here present.',
    'Meet the afterlife\'s least productive team.',
    'Introduce yourself, ghosts.',
    'Ghosts, what is the winner of this team going to spend their money on?',
    'A very large team dinner.',
    'Jeff, ask them anything. Just start with Ghosts.',
    'Ghosts, what\'s the hardest part of being dead at re:Invent?',
    'Hey, I\'m not answering that. I\'m the one asking the questions here.',
    'That\'s the part we care about. When a human says no, they stop.',
    'Ghary, you\'ve been wanting the remote all day.',
    'Spirits, you may enter.',
    'The Bee is the ear. API Gateway and Lambda are the door.',
    'Tonight it\'s a séance. Next week it\'s a murder mystery, a roast, or trivia with your dead coworkers. Same Bee, same TV, new ghosts.',
  ];
  for (const line of lines) { t += 10000; show.hear(line); }
  assert.deepEqual(moves, ['dark', 'summon', 'introduce', 'money', 'answer', 'second', 'decline', 'possess', 'consent', 'close']);
});

test('a cue only moves one scene, only forward, and not twice in the cooldown', () => {
  let t = 100000;
  const show = C.createShow({ now: () => t });
  show.reset();
  assert.equal(show.hear('a very large team dinner'), null, 'a later scene cue does nothing');
  t += 5000;
  assert.equal(show.hear('I call upon the ghosts here present').id, 'summon');
  assert.equal(show.hear('Introduce yourself'), null, 'cooldown');
  t += 5000;
  assert.equal(show.hear('INTRODUCE yourself, ghosts!').id, 'introduce');
  t += 5000;
  assert.equal(show.hear('I call upon the ghosts here present'), null, 'an earlier cue does nothing');
  assert.equal(show.back().id, 'summon');
  assert.equal(show.next().id, 'introduce');
});

test('cues match whole words only', () => {
  assert.equal(C.heard('the remotest chance', ['remote']), false);
  assert.equal(C.heard('Hand over the REMOTE.', ['remote']), true);
  assert.equal(C.heard('dinnertime', ['dinner']), false);
});

test('the phone cue card lists every cue word', () => {
  const card = readFileSync(fileURLToPath(new URL('../../../../../docs/seance-cues.md', import.meta.url)), 'utf8').toLowerCase();
  for (const scene of C.SCENES) for (const cue of scene.cues) assert.ok(card.includes(cue), `docs/seance-cues.md is missing "${cue}"`);
});
