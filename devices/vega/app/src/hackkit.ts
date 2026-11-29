/**
 * Hack kit client for the TV. Plain TypeScript with no React Native imports, so it runs under
 * `node --test` in CI and inside the Vega app unchanged.
 *
 * Agent -> TV:  GET  {api}/commands?deviceId=firetv-1   (each command is delivered once)
 * TV -> agent:  POST {api}/events  {deviceId, kind, data, askAgent}
 */

export type Command = {
  id: string;
  deviceId: string;
  action: string;
  params: Record<string, unknown>;
  ts?: number;
};

/** What the TV is showing right now. Every command folds into this one object. */
export type Screen = {
  title: string;
  body: string;
  emoji: string;
  imageUrl: string;
  background: string;
  accent: string;
  /** Short lines the agent wants on screen as a list (scoreboard, options, steps). */
  items: string[];
  /** Raw "say" text, kept apart from body so a TTS add-on can pick it up later. */
  spoken: string;
  updatedAt: number;
  lastAction: string;
};

export const DEFAULT_SCREEN: Screen = {
  title: 'Hack Kit TV',
  body: 'Waiting for the agent. Press select on the remote to talk to it.',
  emoji: '📺',
  imageUrl: '',
  background: '#0B1020',
  accent: '#FF9900',
  items: [],
  spoken: '',
  updatedAt: 0,
  lastAction: '',
};

const str = (v: unknown, fallback = ''): string =>
  typeof v === 'string' ? v : v === undefined || v === null ? fallback : String(v);

const COLOR = /^#[0-9a-fA-F]{3,8}$|^[a-zA-Z]{3,20}$/;
const color = (v: unknown, fallback: string): string => {
  const s = str(v).trim();
  return COLOR.test(s) ? s : fallback;
};

/**
 * Fold one agent command into the screen. Unknown actions still show up (as text), so a new verb
 * the agent invents on game day is visible instead of silently dropped.
 */
export function applyCommand(screen: Screen, cmd: Command, now = Date.now()): Screen {
  const p = cmd.params || {};
  const base = { ...screen, updatedAt: now, lastAction: cmd.action };
  switch (cmd.action) {
    case 'say':
      return { ...base, body: str(p.text, screen.body), spoken: str(p.text) };
    case 'show':
      return {
        ...base,
        title: str(p.title, screen.title),
        body: str(p.text ?? p.body, screen.body),
        emoji: str(p.emoji, screen.emoji),
        imageUrl: str(p.imageUrl ?? p.image, ''),
        items: Array.isArray(p.items) ? p.items.map(i => str(i)).slice(0, 8) : [],
      };
    case 'theme':
    case 'led':
      return {
        ...base,
        background: color(p.background ?? p.color, screen.background),
        accent: color(p.accent, screen.accent),
      };
    case 'clear':
      return { ...DEFAULT_SCREEN, updatedAt: now, lastAction: cmd.action };
    default:
      return { ...base, body: `${cmd.action}: ${JSON.stringify(p)}` };
  }
}

/** Apply commands oldest first, whatever order the API returned them in. */
export function applyCommands(screen: Screen, cmds: Command[], now = Date.now()): Screen {
  return [...cmds]
    .sort((a, b) => (a.ts ?? 0) - (b.ts ?? 0))
    .reduce((s, c) => applyCommand(s, c, now), screen);
}

export type Fetch = (url: string, init?: { method?: string; headers?: Record<string, string>; body?: string }) => Promise<{
  ok: boolean;
  status: number;
  json(): Promise<unknown>;
}>;

export class HackKitClient {
  private readonly api: string;
  readonly deviceId: string;
  private readonly fetchImpl: Fetch;

  constructor(apiUrl: string, deviceId: string, fetchImpl: Fetch) {
    this.deviceId = deviceId;
    this.fetchImpl = fetchImpl;
    this.api = apiUrl.replace(/\/+$/, '');
    if (!/^https:\/\//.test(this.api)) {
      throw new Error('HACKKIT_API_URL must be an https:// URL (set it in src/config.ts)');
    }
  }

  async pollCommands(): Promise<Command[]> {
    const res = await this.fetchImpl(`${this.api}/commands?deviceId=${encodeURIComponent(this.deviceId)}`);
    if (!res.ok) throw new Error(`GET /commands failed: ${res.status}`);
    const body = (await res.json()) as { commands?: Command[] };
    return Array.isArray(body.commands) ? body.commands : [];
  }

  /** Report something the TV sensed. With askAgent the API waits for the agent and returns its reply. */
  async report(kind: string, data: Record<string, unknown>, askAgent = false, prompt?: string): Promise<string | null> {
    const res = await this.fetchImpl(`${this.api}/events`, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ deviceId: this.deviceId, kind, data, askAgent, ...(prompt ? { prompt } : {}) }),
    });
    if (!res.ok) throw new Error(`POST /events failed: ${res.status}`);
    const body = (await res.json()) as { reply?: string | null };
    return body.reply ?? null;
  }
}

/** Remote buttons worth reporting. Everything else (focus moves while browsing) stays local. */
export const REPORTED_KEYS = new Set(['select', 'playpause', 'play', 'pause', 'menu', 'rewind', 'fastforward', 'up', 'down', 'left', 'right']);

/** Vega key events: eventKeyAction 0 = pressed, 1 = released. Report on release so holds don't spam. */
export function shouldReport(eventType: string | undefined, eventKeyAction: number | undefined): boolean {
  return !!eventType && REPORTED_KEYS.has(eventType) && eventKeyAction === 1;
}
