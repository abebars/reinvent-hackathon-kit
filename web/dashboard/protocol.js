/* The Ghost Channels message contract for a browser page (version 1). The spec is docs/ws-contract.md.
 *
 * Plain JavaScript with no build step. In a page:   <script src="protocol.js"></script>   then   GhostProtocol.parseMessage(raw)
 * It follows the same rules as devices/vega/app/src/protocol.ts, and a test checks that the two agree on every sample.
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.GhostProtocol = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  var PROTOCOL_VERSION = 1;
  var ACTIONS = ['ghost', 'theme', 'nudge_cursor', 'flicker', 'policy', 'clear'];
  var GHOST_STATES = ['appear', 'talk', 'idle', 'leave'];
  var LISTEN_MS_DEFAULT = 45000;
  var POLICY_HOLD_MS_DEFAULT = 6000;
  var TALK_HARD_CAP_MS = 30000;
  var STALE_AFTER_MS = 120000;

  var GHOST_ID = /^[a-z0-9][a-z0-9-]{0,39}$/;
  var ASSET_URL = /^(https?:\/\/|\/)/;
  var HTTP_URL = /^https?:\/\//;
  var AUDIO_URL_MAX = 3000; // S3 presigned URLs signed with role credentials carry a session token: ~1300+ chars
  var LOCALE = /^[a-z]{2,3}-[A-Z]{2}$/;

  function isObject(v) { return typeof v === 'object' && v !== null && !Array.isArray(v); }
  function isInt(v, low, high) {
    return typeof v === 'number' && Number.isInteger(v) && (low === undefined || v >= low) && (high === undefined || v <= high);
  }
  function isString(v, low, high) {
    low = low === undefined ? 1 : low; high = high === undefined ? 1000 : high;
    return typeof v === 'string' && v.length >= low && v.length <= high;
  }
  function has(o, k) { return Object.prototype.hasOwnProperty.call(o, k); }

  function ghostError(p) {
    if (GHOST_STATES.indexOf(p.state) < 0) return 'params.state is not appear, talk, idle or leave';
    if (typeof p.ghostId !== 'string' || !GHOST_ID.test(p.ghostId)) return 'params.ghostId is not a valid ghost id';
    if (!isString(p.emotion, 1, 30)) return 'params.emotion is required';
    if (has(p, 'name') && !isString(p.name, 1, 60)) return 'params.name must be 1 to 60 characters';
    if (has(p, 'imageUrl') && !(isString(p.imageUrl, 1, 500) && ASSET_URL.test(p.imageUrl))) return 'params.imageUrl must be an https URL or a path starting with /';
    if (has(p, 'audioUrl') && !(isString(p.audioUrl, 1, AUDIO_URL_MAX) && HTTP_URL.test(p.audioUrl))) return 'params.audioUrl must be an http(s) URL';
    if (has(p, 'text') && !isString(p.text, 1, 200)) return 'params.text must be 1 to 200 characters';
    if (has(p, 'asks') && typeof p.asks !== 'boolean') return 'params.asks must be a boolean';
    if (has(p, 'listenMs') && !isInt(p.listenMs, 5000, 120000)) return 'params.listenMs must be an integer from 5000 to 120000';
    if (has(p, 'durationMs') && !isInt(p.durationMs, 1000, 30000)) return 'params.durationMs must be an integer from 1000 to 30000';
    if (has(p, 'voice')) {
      var v = p.voice;
      if (!isObject(v)) return 'params.voice must be an object';
      if (has(v, 'voiceId') && !isString(v.voiceId, 1, 40)) return 'params.voice.voiceId must be 1 to 40 characters';
      if (has(v, 'locale') && !(typeof v.locale === 'string' && LOCALE.test(v.locale))) return 'params.voice.locale must look like en-GB';
      var keys = ['rate', 'pitch'];
      for (var i = 0; i < keys.length; i++) {
        var n = v[keys[i]];
        if (has(v, keys[i]) && !(typeof n === 'number' && n >= 0.5 && n <= 2)) return 'params.voice.' + keys[i] + ' must be a number from 0.5 to 2';
      }
    }
    if (p.state === 'appear' && !(has(p, 'name') && has(p, 'imageUrl'))) return 'appear needs name and imageUrl';
    if (p.state === 'talk' && !(has(p, 'name') && has(p, 'imageUrl') && has(p, 'text'))) return 'talk needs name, imageUrl and text';
    return null;
  }

  function paramsError(action, p) {
    switch (action) {
      case 'ghost': return ghostError(p);
      case 'theme':
        if (!(has(p, 'background') || has(p, 'accent'))) return 'theme needs background or accent';
        if (has(p, 'background') && !isString(p.background, 1, 30)) return 'params.background must be 1 to 30 characters';
        if (has(p, 'accent') && !isString(p.accent, 1, 30)) return 'params.accent must be 1 to 30 characters';
        return null;
      case 'nudge_cursor': return isInt(p.durationMs, 500, 10000) ? null : 'params.durationMs must be an integer from 500 to 10000';
      case 'flicker': return isInt(p.durationMs, 200, 5000) ? null : 'params.durationMs must be an integer from 200 to 5000';
      case 'policy':
        if (p.decision !== 'ALLOW' && p.decision !== 'DENY') return 'params.decision must be ALLOW or DENY';
        if (!isString(p.tool, 1, 60) || !isString(p.rule, 1, 160) || !isString(p.requestId, 1, 100)) return 'policy needs tool, rule and requestId';
        if (has(p, 'ghostId') && !(typeof p.ghostId === 'string' && GHOST_ID.test(p.ghostId))) return 'params.ghostId is not a valid ghost id';
        if (has(p, 'holdMs') && !isInt(p.holdMs, 2000, 15000)) return 'params.holdMs must be an integer from 2000 to 15000';
        return null;
      case 'clear': return Object.keys(p).length === 0 ? null : 'clear takes no params';
    }
    return null;
  }

  /** Parse one frame (a string) or one polled command (an object). Never throws. Returns {ok, message} or {ok:false, error}. */
  function parseMessage(raw) {
    var value = raw;
    if (typeof raw === 'string') {
      try { value = JSON.parse(raw); } catch (e) { return { ok: false, error: 'not valid JSON' }; }
    }
    if (!isObject(value)) return { ok: false, error: 'not a JSON object' };
    if (value.v !== PROTOCOL_VERSION) return { ok: false, error: 'unsupported version ' + String(value.v) };
    if (!isString(value.id, 8, 64)) return { ok: false, error: 'id must be a string of 8 to 64 characters' };
    if (has(value, 'seq') && !isInt(value.seq, 0)) return { ok: false, error: 'seq must be a non-negative integer' };
    if (!isInt(value.ts, 0)) return { ok: false, error: 'ts must be a non-negative integer' };
    if (!isString(value.deviceId, 1, 64)) return { ok: false, error: 'deviceId is required' };
    if (ACTIONS.indexOf(value.action) < 0) return { ok: false, error: 'unknown action ' + String(value.action) };
    if (!isObject(value.params)) return { ok: false, error: 'params must be an object' };
    var problem = paramsError(value.action, value.params);
    if (problem) return { ok: false, error: problem };
    return { ok: true, message: value };
  }

  /** Sort order for messages: ts, then seq, then id. Use it with Array.sort. */
  function compareMessages(a, b) {
    return (a.ts - b.ts) || ((a.seq || 0) - (b.seq || 0)) || (a.id < b.id ? -1 : a.id > b.id ? 1 : 0);
  }

  /** True if a message is too old to play (a poll after a gap can hand over old queued messages). */
  function isStale(message, nowMs, maxAgeMs) {
    return nowMs - message.ts > (maxAgeMs === undefined ? STALE_AFTER_MS : maxAgeMs);
  }

  /** Remembers the last `limit` message ids, so a message that arrives twice plays once. */
  function Deduper(limit) {
    this.limit = limit || 500;
    this.order = [];
    this.seen = new Set();
  }
  /** True the first time an id is seen, false after that. */
  Deduper.prototype.firstTime = function (id) {
    if (this.seen.has(id)) return false;
    this.seen.add(id);
    this.order.push(id);
    if (this.order.length > this.limit) this.seen.delete(this.order.shift());
    return true;
  };

  /** How long to hold a talk line: durationMs if given, else max(2000, 400 ms a word), never over 30 s. */
  function talkHoldMs(params) {
    if (params.durationMs !== undefined) return Math.min(params.durationMs, TALK_HARD_CAP_MS);
    var words = String(params.text || '').trim().split(/\s+/).filter(Boolean).length;
    return Math.min(Math.max(2000, words * 400), TALK_HARD_CAP_MS);
  }
  function listenMs(params) { return params.listenMs === undefined ? LISTEN_MS_DEFAULT : params.listenMs; }
  function policyHoldMs(params) { return params.holdMs === undefined ? POLICY_HOLD_MS_DEFAULT : params.holdMs; }

  /** Turn a path like /ghosts/x.png into a full URL using a base. Absolute URLs pass through. */
  function resolveAsset(url, assetBase) {
    return url.charAt(0) === '/' ? String(assetBase).replace(/\/+$/, '') + url : url;
  }

  return {
    PROTOCOL_VERSION: PROTOCOL_VERSION, ACTIONS: ACTIONS, GHOST_STATES: GHOST_STATES,
    LISTEN_MS_DEFAULT: LISTEN_MS_DEFAULT, POLICY_HOLD_MS_DEFAULT: POLICY_HOLD_MS_DEFAULT,
    TALK_HARD_CAP_MS: TALK_HARD_CAP_MS, STALE_AFTER_MS: STALE_AFTER_MS,
    parseMessage: parseMessage, compareMessages: compareMessages, isStale: isStale, Deduper: Deduper,
    talkHoldMs: talkHoldMs, listenMs: listenMs, policyHoldMs: policyHoldMs, resolveAsset: resolveAsset,
  };
});
