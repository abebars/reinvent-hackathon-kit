// The Ghost Channels message contract, Fire TV side (version 1). The spec is docs/ws-contract.md.
// Pure TypeScript with no React or network, so it runs under plain Node and is tested with `make vega-test`.
// The Python side is app/agent/contract.py. Both are tested against the samples in contracts/ws/.

export const PROTOCOL_VERSION = 1;
export const ACTIONS = ['ghost', 'theme', 'nudge_cursor', 'flicker', 'policy', 'clear'] as const;
export const GHOST_STATES = ['appear', 'talk', 'idle', 'leave'] as const;

export type Action = (typeof ACTIONS)[number];
export type GhostState = (typeof GHOST_STATES)[number];

export const LISTEN_MS_DEFAULT = 45000;
export const POLICY_HOLD_MS_DEFAULT = 6000;
export const TALK_HARD_CAP_MS = 30000;
export const STALE_AFTER_MS = 120000;

export type VoiceHint = { voiceId?: string; locale?: string; rate?: number; pitch?: number };

export type GhostParams = {
  state: GhostState;
  ghostId: string;
  emotion: string;
  name?: string;
  imageUrl?: string;
  text?: string;
  audioUrl?: string;
  asks?: boolean;
  listenMs?: number;
  durationMs?: number;
  voice?: VoiceHint;
};
export type ThemeParams = { background?: string; accent?: string };
export type NudgeCursorParams = { durationMs: number };
export type FlickerParams = { durationMs: number };
export type PolicyParams = {
  decision: 'ALLOW' | 'DENY';
  tool: string;
  rule: string;
  requestId: string;
  ghostId?: string;
  holdMs?: number;
};

type Envelope = { v: number; id: string; seq?: number; ts: number; deviceId: string };

export type GhostMessage = Envelope & { action: 'ghost'; params: GhostParams };
export type ThemeMessage = Envelope & { action: 'theme'; params: ThemeParams };
export type NudgeCursorMessage = Envelope & { action: 'nudge_cursor'; params: NudgeCursorParams };
export type FlickerMessage = Envelope & { action: 'flicker'; params: FlickerParams };
export type PolicyMessage = Envelope & { action: 'policy'; params: PolicyParams };
export type ClearMessage = Envelope & { action: 'clear'; params: Record<string, never> };

export type ProtocolMessage = GhostMessage | ThemeMessage | NudgeCursorMessage | FlickerMessage | PolicyMessage | ClearMessage;

/** `error` says why a message was dropped. The TV logs it and carries on. It never throws. */
export type ParseResult = { ok: true; message: ProtocolMessage } | { ok: false; error: string };

const GHOST_ID = /^[a-z0-9][a-z0-9-]{0,39}$/;
const ASSET_URL = /^(https?:\/\/|\/)/;
const HTTP_URL = /^https?:\/\//;
/** S3 presigned URLs signed with role credentials carry a session token: ~1300+ chars. */
export const AUDIO_URL_MAX = 3000;
const LOCALE = /^[a-z]{2,3}-[A-Z]{2}$/;

const isObject = (value: unknown): value is Record<string, unknown> => typeof value === 'object' && value !== null && !Array.isArray(value);
const isInt = (value: unknown, low?: number, high?: number): value is number =>
  typeof value === 'number' && Number.isInteger(value) && (low === undefined || value >= low) && (high === undefined || value <= high);
const isString = (value: unknown, low = 1, high = 1000): value is string => typeof value === 'string' && value.length >= low && value.length <= high;

function ghostError(p: Record<string, unknown>): string | null {
  if (!(GHOST_STATES as readonly unknown[]).includes(p.state)) return 'params.state is not appear, talk, idle or leave';
  if (typeof p.ghostId !== 'string' || !GHOST_ID.test(p.ghostId)) return 'params.ghostId is not a valid ghost id';
  if (!isString(p.emotion, 1, 30)) return 'params.emotion is required';
  if ('name' in p && !isString(p.name, 1, 60)) return 'params.name must be 1 to 60 characters';
  if ('imageUrl' in p && !(isString(p.imageUrl, 1, 500) && ASSET_URL.test(p.imageUrl))) return 'params.imageUrl must be an https URL or a path starting with /';
  if ('audioUrl' in p && !(isString(p.audioUrl, 1, AUDIO_URL_MAX) && HTTP_URL.test(p.audioUrl))) return 'params.audioUrl must be an http(s) URL';
  if ('text' in p && !isString(p.text, 1, 200)) return 'params.text must be 1 to 200 characters';
  if ('asks' in p && typeof p.asks !== 'boolean') return 'params.asks must be a boolean';
  if ('listenMs' in p && !isInt(p.listenMs, 5000, 120000)) return 'params.listenMs must be an integer from 5000 to 120000';
  if ('durationMs' in p && !isInt(p.durationMs, 1000, 30000)) return 'params.durationMs must be an integer from 1000 to 30000';
  if ('voice' in p) {
    const v = p.voice;
    if (!isObject(v)) return 'params.voice must be an object';
    if ('voiceId' in v && !isString(v.voiceId, 1, 40)) return 'params.voice.voiceId must be 1 to 40 characters';
    if ('locale' in v && !(typeof v.locale === 'string' && LOCALE.test(v.locale))) return 'params.voice.locale must look like en-GB';
    for (const key of ['rate', 'pitch']) {
      const n = v[key];
      if (key in v && !(typeof n === 'number' && n >= 0.5 && n <= 2)) return `params.voice.${key} must be a number from 0.5 to 2`;
    }
  }
  if (p.state === 'appear' && !('name' in p && 'imageUrl' in p)) return 'appear needs name and imageUrl';
  if (p.state === 'talk' && !('name' in p && 'imageUrl' in p && 'text' in p)) return 'talk needs name, imageUrl and text';
  return null;
}

function paramsError(action: Action, p: Record<string, unknown>): string | null {
  switch (action) {
    case 'ghost':
      return ghostError(p);
    case 'theme':
      if (!('background' in p || 'accent' in p)) return 'theme needs background or accent';
      if ('background' in p && !isString(p.background, 1, 30)) return 'params.background must be 1 to 30 characters';
      if ('accent' in p && !isString(p.accent, 1, 30)) return 'params.accent must be 1 to 30 characters';
      return null;
    case 'nudge_cursor':
      return isInt(p.durationMs, 500, 10000) ? null : 'params.durationMs must be an integer from 500 to 10000';
    case 'flicker':
      return isInt(p.durationMs, 200, 5000) ? null : 'params.durationMs must be an integer from 200 to 5000';
    case 'policy':
      if (p.decision !== 'ALLOW' && p.decision !== 'DENY') return 'params.decision must be ALLOW or DENY';
      if (!isString(p.tool, 1, 60) || !isString(p.rule, 1, 160) || !isString(p.requestId, 1, 100)) return 'policy needs tool, rule and requestId';
      if ('ghostId' in p && !(typeof p.ghostId === 'string' && GHOST_ID.test(p.ghostId))) return 'params.ghostId is not a valid ghost id';
      if ('holdMs' in p && !isInt(p.holdMs, 2000, 15000)) return 'params.holdMs must be an integer from 2000 to 15000';
      return null;
    case 'clear':
      return Object.keys(p).length === 0 ? null : 'clear takes no params';
  }
}

/** Parse one WebSocket frame (a string) or one polled command (an object). Never throws. */
export function parseMessage(raw: unknown): ParseResult {
  let value: unknown = raw;
  if (typeof raw === 'string') {
    try {
      value = JSON.parse(raw);
    } catch {
      return { ok: false, error: 'not valid JSON' };
    }
  }
  if (!isObject(value)) return { ok: false, error: 'not a JSON object' };
  if (value.v !== PROTOCOL_VERSION) return { ok: false, error: `unsupported version ${String(value.v)}` };
  if (!isString(value.id, 8, 64)) return { ok: false, error: 'id must be a string of 8 to 64 characters' };
  if ('seq' in value && !isInt(value.seq, 0)) return { ok: false, error: 'seq must be a non-negative integer' };
  if (!isInt(value.ts, 0)) return { ok: false, error: 'ts must be a non-negative integer' };
  if (!isString(value.deviceId, 1, 64)) return { ok: false, error: 'deviceId is required' };
  if (!(ACTIONS as readonly unknown[]).includes(value.action)) return { ok: false, error: `unknown action ${String(value.action)}` };
  if (!isObject(value.params)) return { ok: false, error: 'params must be an object' };
  const problem = paramsError(value.action as Action, value.params);
  if (problem) return { ok: false, error: problem };
  return { ok: true, message: value as unknown as ProtocolMessage };
}

/** True if a message is too old to play. A poll after the socket was down can hand over old queued messages. */
export function isStale(message: { ts: number }, nowMs: number, maxAgeMs = STALE_AFTER_MS): boolean {
  return nowMs - message.ts > maxAgeMs;
}

/** Sort order for messages: ts, then seq, then id. Use it with Array.sort. */
export function compareMessages(a: { ts: number; seq?: number; id: string }, b: { ts: number; seq?: number; id: string }): number {
  return a.ts - b.ts || (a.seq ?? 0) - (b.seq ?? 0) || (a.id < b.id ? -1 : a.id > b.id ? 1 : 0);
}

/** Remembers the last `limit` message ids, so a message that arrives on both the socket and polling plays once. */
export class Deduper {
  limit: number;
  order: string[] = [];
  seen = new Set<string>();

  constructor(limit = 500) {
    this.limit = limit;
  }

  /** True the first time an id is seen, false after that. */
  firstTime(id: string): boolean {
    if (this.seen.has(id)) return false;
    this.seen.add(id);
    this.order.push(id);
    if (this.order.length > this.limit) {
      const oldest = this.order.shift();
      if (oldest !== undefined) this.seen.delete(oldest);
    }
    return true;
  }
}

/** How long to hold a `talk` line: durationMs if given, else max(2000, 400 ms per word), never over 30 s. */
export function talkHoldMs(params: Pick<GhostParams, 'text' | 'durationMs'>): number {
  if (params.durationMs !== undefined) return Math.min(params.durationMs, TALK_HARD_CAP_MS);
  const words = (params.text ?? '').trim().split(/\s+/).filter(Boolean).length;
  return Math.min(Math.max(2000, words * 400), TALK_HARD_CAP_MS);
}

/** How long to show the "listening" cue after a line that asks a question. */
export function listenMs(params: Pick<GhostParams, 'listenMs'>): number {
  return params.listenMs ?? LISTEN_MS_DEFAULT;
}

/** How long to show a policy card. */
export function policyHoldMs(params: Pick<PolicyParams, 'holdMs'>): number {
  return params.holdMs ?? POLICY_HOLD_MS_DEFAULT;
}

/** Turn a path like /ghosts/x.png into a full URL using the TV's asset base. Absolute URLs pass through. */
export function resolveAsset(url: string, assetBase: string): string {
  return url.startsWith('/') ? `${assetBase.replace(/\/+$/, '')}${url}` : url;
}
