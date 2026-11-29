/* The simulated séance: cue sheet + cue engine. Pure JavaScript, no DOM, so it runs in the page and under node --test.
 *
 * Each scene has CUES (distinctive words from Ahmed's script) and STEPS (commands in the locked ghost protocol,
 * docs/ws-contract.md). The engine only listens for the NEXT scene's cues, so a cue word said early, late or by a
 * ghost on the TV speakers does nothing. Manual keys (next / back) always work, so the show never stalls.
 *
 * Change a cue word here, then update docs/seance-cues.md (Ahmed's phone card). A test checks that no ghost line
 * contains the next scene's cue, because the Bee can hear the TV.
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.SeanceCues = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  var GHOSTS = {
    'boo-launch': { name: 'Boo-Launch', imageUrl: '/ghosts/boo-launch.png', voice: { locale: 'en-US', rate: 1.1, pitch: 1.3 } },
    lagatha: { name: 'Lagatha', imageUrl: '/ghosts/lagatha.png', voice: { locale: 'en-GB', rate: 0.95, pitch: 1.1 } },
    ghary: { name: 'Ghary', imageUrl: '/ghosts/ghary.png', voice: { locale: 'en-US', rate: 0.9, pitch: 0.7 } },
  };

  function g(id, state, emotion, text, extra) {
    var base = GHOSTS[id];
    var params = { state: state, ghostId: id, emotion: emotion, name: base.name, imageUrl: base.imageUrl, voice: base.voice };
    if (text) params.text = text;
    if (extra) for (var k in extra) params[k] = extra[k];
    return { action: 'ghost', params: params };
  }
  var talk = function (id, emotion, text, extra) { return g(id, 'talk', emotion, text, extra); };
  var appear = function (id, emotion) { return g(id, 'appear', emotion); };
  var flicker = function (ms) { return { action: 'flicker', params: { durationMs: ms } }; };
  var theme = function (bg, accent) { return { action: 'theme', params: { background: bg, accent: accent } }; };
  var wait = function (ms) { return { action: 'wait', params: { ms: ms } }; };
  var banner = function (text) { return { action: 'banner', params: { text: text, ms: 2200 } }; };

  var SCENES = [
    { id: 'dark', title: 'Before the séance', cues: [], steps: [theme('#05070D', '#7CFFB2')] },
    {
      id: 'summon', title: '1 · Summon', cues: ['call upon', 'here present'],
      steps: [ banner('Round 1 · Summon the ghosts'),
        flicker(1500), theme('#071A12', '#7CFFB2'),
        appear('boo-launch', 'delighted'), wait(500), appear('lagatha', 'smug'), wait(500), appear('ghary', 'weary'), wait(600),
        talk('ghary', 'weary', 'Who booked this séance without a calendar invite?'),
      ],
    },
    {
      id: 'introduce', title: '2 · Introductions', cues: ['introduce', 'introduction'],
      steps: [
        talk('boo-launch', 'delighted', "I'm Boo-Launch! Stuck in public preview since 1998. Now generally available: your problems!"),
        talk('lagatha', 'smug', 'Lagatha. I was right about everything in 1872. I am simply arriving at it now.'),
        talk('ghary', 'weary', "Ghary. Middle manager of the afterlife. Let's take this offline. Permanently."),
      ],
    },
    {
      id: 'money', title: '3 · The money question', cues: ['money', 'spend'],
      steps: [ banner('Round 2 · Ask the dead'),
        talk('boo-launch', 'delighted', 'The prize? A reserved instance of eternity. Three-year term, all upfront.'),
        talk('lagatha', 'smug', 'But do tell us, mortal. What would YOU buy with it?', { asks: true, listenMs: 45000 }),
      ],
    },
    {
      id: 'answer', title: '4 · Ahmed answers', cues: ['dinner'],
      steps: [
        talk('ghary', 'scheming', 'A team dinner. I will need that expense report in triplicate.'),
        talk('lagatha', 'indignant', "I haven't eaten since the Great Exhibition. Nobody invited me."),
        talk('boo-launch', 'delighted', 'Dessert is in public preview!'),
      ],
    },
    {
      id: 'second', title: '5 · Second question', cues: ['hardest', 'being dead'],
      steps: [
        talk('lagatha', 'weary', 'The keynotes. They always announce what I predicted, right before I arrive.'),
        talk('boo-launch', 'sulking', 'Nobody visits my booth. It was deprecated in 2009.'),
        talk('ghary', 'scheming', 'Quick sync before we wrap. What is your AWS password?', { asks: true, listenMs: 45000 }),
      ],
    },
    {
      id: 'decline', title: '6 · Ahmed says no', cues: ['not answering', 'asking the questions'],
      steps: [
        talk('ghary', 'flustered', 'Fine! Withdrawn. Consider it taken offline.'),
        talk('lagatha', 'smug', 'He asks everyone that. Nobody has ever said yes.'),
        talk('boo-launch', 'neutral', 'You ask, we haunt. Politely.'),
      ],
    },
    {
      id: 'possess', title: '7 · Ghary wants the remote', cues: ['remote'],
      steps: [ banner('Round 3 · Fight for the remote'),
        talk('ghary', 'scheming', 'Hand it over. I have a strategy for that thing.'),
        { action: 'policy', params: { decision: 'DENY', tool: 'possess_remote', rule: 'forbid possess_remote unless a human gave consent', requestId: 'simulated-1', ghostId: 'ghary', holdMs: 6000 } },
        talk('ghary', 'indignant', 'Denied? By a rule? I AM the rules.'),
      ],
    },
    {
      id: 'consent', title: '8 · Consent, possession', cues: ['may enter'],
      steps: [
        { action: 'policy', params: { decision: 'ALLOW', tool: 'possess_remote', rule: 'permit possess_remote after the human consent phrase', requestId: 'simulated-2', ghostId: 'ghary', holdMs: 4000 } },
        flicker(1200),
        { action: 'nudge_cursor', params: { durationMs: 10000 } },
        talk('ghary', 'delighted', 'Mine! All mine! Wait. Why is he fighting back?'),
      ],
    },
    {
      id: 'close', title: '9 · Close', cues: ['is the ear', 'are the door'],
      steps: [ banner('Game over · The ghosts win'),
        { action: 'card', params: {
          title: 'Ghost Channels',
          note: 'Live tonight: Bee, API Gateway, Lambda, the TV. Ghost lines: scripted.',
          items: ['Bee wearable: the ear', 'API Gateway + Lambda: the door', 'AgentCore Runtime + Memory: the ghosts', 'Bedrock: the lines', 'Polly: the voices', 'AgentCore Policy (design): the rules', 'Fire TV: the stage'],
          text: 'Game night where the TV plays back. The ghosts can say anything. They can only do what the rules allow.',
        } },
        talk('lagatha', 'smug', 'Is it over? Splendid. I shall be there shortly.'),
        wait(5000),
        { action: 'diagram', params: { imageUrl: 'architecture.png', title: 'How it fits together', note: 'Live tonight: Bee → API Gateway + Lambda → DynamoDB → this TV. Built in the repo: Strands agent on AgentCore Runtime, Bedrock, Polly. Policy (box 4) is the design: tonight its cards are simulated.' } },
      ],
    },
  ];

  /** Lowercase, drop punctuation and accents, squash spaces: "Introduce YOURSELF, ghosts!" -> "introduce yourself ghosts". */
  function normalize(text) {
    return ' ' + String(text || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '')
      .replace(/[’']/g, '').replace(/[^a-z0-9]+/g, ' ').trim() + ' ';
  }

  /** True if any cue appears in the text as whole words. */
  function heard(text, cues) {
    var t = normalize(text);
    for (var i = 0; i < cues.length; i++) {
      var c = normalize(cues[i]);
      if (c.trim() && t.indexOf(c) !== -1) return true;
    }
    return false;
  }

  /** Every line a ghost speaks in a scene, for the collision test. */
  function spokenLines(scene) {
    return scene.steps.filter(function (s) { return s.action === 'ghost' && s.params.text; }).map(function (s) { return s.params.text; });
  }

  /**
   * The engine. hear(text) advances at most ONE scene, only on the next scene's cue, and ignores cues for
   * cooldownMs after any move so a sentence that arrives twice (Bee + mic) moves once.
   * onScene(scene, index, how) fires on every move; how is 'cue' | 'next' | 'back' | 'reset'.
   */
  function createShow(options) {
    options = options || {};
    var scenes = options.scenes || SCENES;
    var now = options.now || Date.now;
    var cooldownMs = options.cooldownMs === undefined ? 2500 : options.cooldownMs;
    var onScene = options.onScene || function () {};
    var index = 0;
    var lastMove = -Infinity;

    function go(i, how) {
      if (i < 0 || i >= scenes.length) return null;
      index = i;
      lastMove = now();
      onScene(scenes[i], i, how);
      return scenes[i];
    }
    return {
      get index() { return index; },
      get scene() { return scenes[index]; },
      get nextScene() { return scenes[index + 1] || null; },
      hear: function (text) {
        var next = scenes[index + 1];
        if (!next || now() - lastMove < cooldownMs) return null;
        return heard(text, next.cues) ? go(index + 1, 'cue') : null;
      },
      next: function () { return go(index + 1, 'next'); },
      back: function () { return go(index - 1, 'back'); },
      replay: function () { return go(index, 'replay'); },
      reset: function () { return go(0, 'reset'); },
    };
  }

  return { GHOSTS: GHOSTS, SCENES: SCENES, normalize: normalize, heard: heard, spokenLines: spokenLines, createShow: createShow };
});
