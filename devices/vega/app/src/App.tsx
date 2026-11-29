/**
 * Hack Kit TV: a full-screen "agent display" for Fire TV on Vega OS.
 *
 * - Polls the kit's device API every second and renders say / show / theme / clear commands.
 * - Sends remote presses to POST /events with askAgent, and shows the agent's reply.
 *
 * Game day: change the look in styles below and the prompt in onKey(). The wiring stays.
 */
import React, { useCallback, useEffect, useRef, useState } from 'react';
import { Image, StyleSheet, Text, View } from 'react-native';
import { useTVEventHandler, type HWEvent } from '@amazon-devices/react-native-kepler';

import { DEVICE_ID, HACKKIT_API_URL, POLL_MS } from './config';
import { DEFAULT_SCREEN, HackKitClient, applyCommands, shouldReport, type Screen } from './hackkit';

type Status = 'connecting' | 'live' | 'offline' | 'thinking';

const client = (() => {
  try {
    return new HackKitClient(HACKKIT_API_URL, DEVICE_ID, fetch as never);
  } catch {
    return null; // config not set yet: the screen says so instead of crashing
  }
})();

export const App = () => {
  const [screen, setScreen] = useState<Screen>(DEFAULT_SCREEN);
  const [status, setStatus] = useState<Status>(client ? 'connecting' : 'offline');
  const [lastKey, setLastKey] = useState('');
  const busy = useRef(false);

  // Agent -> TV. One request at a time, never overlapping, so a slow network can't pile up.
  useEffect(() => {
    if (!client) return;
    let alive = true;
    let timer: ReturnType<typeof setTimeout>;
    const tick = async () => {
      try {
        const cmds = await client.pollCommands();
        if (alive && cmds.length) setScreen(s => applyCommands(s, cmds));
        if (alive) setStatus(st => (st === 'thinking' ? st : 'live'));
      } catch {
        if (alive) setStatus('offline');
      } finally {
        if (alive) timer = setTimeout(tick, POLL_MS);
      }
    };
    tick();
    return () => {
      alive = false;
      clearTimeout(timer);
    };
  }, []);

  // TV -> agent. Select asks the agent; other keys are reported so the agent can react if it wants.
  const onKey = useCallback(async (key: string) => {
    if (!client || busy.current) return;
    setLastKey(key);
    const ask = key === 'select' || key === 'playpause';
    if (!ask) {
      client.report('remote.press', { key }).catch(() => setStatus('offline'));
      return;
    }
    busy.current = true;
    setStatus('thinking');
    try {
      const reply = await client.report(
        'remote.press',
        { key },
        true,
        `The viewer pressed ${key} on the Fire TV remote. Respond by calling device_send for ${DEVICE_ID} with action "show" (title, text, emoji).`,
      );
      // The agent normally answers with a device_send command (picked up by polling). If it only
      // replied in text, show that so the press never feels ignored.
      if (reply) setScreen(s => (Date.now() - s.updatedAt > 1500 ? { ...s, body: reply, updatedAt: Date.now() } : s));
      setStatus('live');
    } catch {
      setStatus('offline');
    } finally {
      busy.current = false;
    }
  }, []);

  useTVEventHandler((evt: HWEvent) => {
    if (shouldReport(evt?.eventType, evt?.eventKeyAction)) onKey(evt.eventType);
  });

  return (
    <View style={[styles.root, { backgroundColor: screen.background }]}>
      <View style={styles.header}>
        <Text style={[styles.title, { color: screen.accent }]} numberOfLines={1}>
          {screen.emoji} {screen.title}
        </Text>
        <Text style={styles.status}>{statusLabel(status)}</Text>
      </View>

      <View style={styles.main}>
        {screen.imageUrl ? <Image source={{ uri: screen.imageUrl }} style={styles.image} resizeMode="contain" /> : null}
        <View style={styles.textCol}>
          <Text style={styles.body}>{client ? screen.body : 'Set HACKKIT_API_URL in src/config.ts (make vega-config).'}</Text>
          {screen.items.map((item, i) => (
            <Text key={i} style={styles.item}>
              <Text style={{ color: screen.accent }}>{i + 1}. </Text>
              {item}
            </Text>
          ))}
        </View>
      </View>

      <Text style={styles.footer}>
        Press select to ask the agent{lastKey ? `  ·  last key: ${lastKey}` : ''}
      </Text>
    </View>
  );
};

const statusLabel = (s: Status) =>
  ({ connecting: '◌ connecting', live: '● live', offline: '○ offline', thinking: '◐ thinking…' })[s];

// TV rules: 10-foot UI, nothing under 24 px, keep a safe margin from the screen edge.
const styles = StyleSheet.create({
  root: { flex: 1, paddingHorizontal: 96, paddingVertical: 54 },
  header: { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' },
  title: { fontSize: 56, fontWeight: '700', flexShrink: 1 },
  status: { fontSize: 28, color: '#C8CCD8' },
  main: { flex: 1, flexDirection: 'row', alignItems: 'center', gap: 48 },
  image: { width: 640, height: 480, borderRadius: 16 },
  textCol: { flex: 1 },
  body: { fontSize: 64, lineHeight: 80, color: '#FFFFFF', fontWeight: '600' },
  item: { fontSize: 40, lineHeight: 56, color: '#E6E8EF', marginTop: 8 },
  footer: { fontSize: 26, color: '#8A90A2' },
});
