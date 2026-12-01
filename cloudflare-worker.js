/**
 * CloudKeepAlive — Free 24/7 Cloudflare Worker (PC-Free Keep-Alive)
 * ==================================================================
 * Deploy once on Cloudflare Workers (Free tier: 100,000 requests/day + Cron Triggers).
 * Keeps Render, Fly.io, Glitch, Koyeb, and custom deployments awake 24/7 with zero jitter.
 *
 * Setup:
 * 1. Create a Worker in Cloudflare Dashboard -> Paste this code.
 * 2. Add your URLs to TARGET_URLS below (or set ENV variable TARGET_URLS).
 * 3. Under Worker Settings -> Triggers -> Cron Triggers -> Add: */10 * * * *
 */

const DEFAULT_URLS = [
  // "https://your-app.onrender.com",
];

async function pingAll(env) {
  const rawEnv = env?.TARGET_URLS || "";
  const envUrls = rawEnv
    .split(/[\s,]+/)
    .map((u) => u.trim())
    .filter(Boolean);

  const targets = envUrls.length > 0 ? envUrls : DEFAULT_URLS;
  if (targets.length === 0) {
    return { ok: true, message: "No target URLs configured." };
  }

  const results = await Promise.all(
    targets.map(async (url) => {
      const start = Date.now();
      try {
        const res = await fetch(url, {
          method: "GET",
          headers: { "User-Agent": "CloudKeepAlive-Worker/1.0" },
        });
        return { url, status: res.status, latencyMs: Date.now() - start, ok: true };
      } catch (err) {
        return { url, error: err.message, latencyMs: Date.now() - start, ok: false };
      }
    })
  );

  return { ok: true, timestamp: new Date().toISOString(), results };
}

export default {
  // Triggered automatically by Cloudflare Cron (e.g. */10 * * * *) even when your PC is off
  async scheduled(_event, env, ctx) {
    ctx.waitUntil(pingAll(env));
  },

  // Optional HTTP trigger for manual testing in browser
  async fetch(_request, env) {
    const report = await pingAll(env);
    return new Response(JSON.stringify(report, null, 2), {
      headers: { "content-type": "application/json" },
    });
  },
};
