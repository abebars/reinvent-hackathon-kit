/* The connection from a browser page to the Ghost Channels backend. See docs/browser-front-end.md.
 *
 *   <script src="protocol.js"></script>
 *   <script src="ghost-client.js"></script>
 *   const client = GhostClient.start({ api, deviceId: 'firetv-1', onMessage: (m) => { ... } });
 *   client.reportKey('select');   // tell the backend a key was pressed
 *
 * It polls GET {api}/commands?deviceId=... and hands your page each message ONCE, in order. It has already
 * dropped invalid messages, other devices' messages, stale ones (older than 2 minutes) and duplicates.
 * The backend hands each message over once and then deletes it, so only ONE page may poll a device id.
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory(require('./protocol.js'));
  else root.GhostClient = factory(root.GhostProtocol);
})(typeof self !== 'undefined' ? self : this, function (P) {
  'use strict';

  /**
   * options: api (required), deviceId (default 'firetv-1'), onMessage (required),
   *   onStatus('live' | 'offline'), onDropped(reason, raw), intervalMs (default 1000),
   *   fetch, now, autostart (default true: tests set it false and call pollOnce()).
   */
  function start(options) {
    var api = String(options.api).replace(/\/+$/, '');
    var deviceId = options.deviceId || 'firetv-1';
    var doFetch = options.fetch || (typeof fetch !== 'undefined' ? fetch.bind(globalThis) : null);
    var now = options.now || Date.now;
    var intervalMs = options.intervalMs || 1000;
    var deduper = new P.Deduper(500);
    var stopped = false;
    var timer = null;

    function status(s) { if (options.onStatus) options.onStatus(s); }
    function dropped(reason, raw) { if (options.onDropped) options.onDropped(reason, raw); }

    /** One poll. Returns how many messages were handed to onMessage. */
    async function pollOnce() {
      var commands;
      try {
        var res = await doFetch(api + '/commands?deviceId=' + encodeURIComponent(deviceId));
        if (!res.ok) throw new Error('HTTP ' + res.status);
        commands = (await res.json()).commands || [];
        status('live');
      } catch (err) {
        status('offline');
        return 0;
      }
      var messages = [];
      commands.forEach(function (raw) {
        var parsed = P.parseMessage(raw);
        if (!parsed.ok) return dropped(parsed.error, raw);
        var m = parsed.message;
        if (m.deviceId !== deviceId) return dropped('another device', raw);
        if (P.isStale(m, now())) return dropped('stale', raw);
        if (!deduper.firstTime(m.id)) return dropped('duplicate', raw);
        messages.push(m);
      });
      messages.sort(P.compareMessages).forEach(function (m) { options.onMessage(m); });
      return messages.length;
    }

    async function loop() {
      if (stopped) return;
      await pollOnce();
      if (!stopped) timer = setTimeout(loop, intervalMs);
    }

    /** Tell the backend a remote key was pressed. It never asks the agent anything. Returns true if it was sent. */
    async function reportKey(key) {
      try {
        var res = await doFetch(api + '/events', {
          method: 'POST',
          headers: { 'content-type': 'application/json' },
          body: JSON.stringify({ deviceId: deviceId, kind: 'remote.press', data: { key: key } }),
        });
        return !!res.ok;
      } catch (err) {
        return false;
      }
    }

    function stop() { stopped = true; if (timer) clearTimeout(timer); }

    if (options.autostart !== false) loop();
    return { pollOnce: pollOnce, reportKey: reportKey, stop: stop };
  }

  return { start: start };
});
