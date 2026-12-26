// Reads a YouTube transcript through the page's own "Show transcript" button.
// Run in a browser tab that is already on https://www.youtube.com/watch?v=ID.
// Uses only what any viewer sees. It does not sign in, solve checks, or call hidden caption addresses.
// Returns one string: a status line, details, then "[mm:ss] text" lines of about 30 seconds each.
await (async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const until = async (f, ms) => { for (let t = 0; t < ms; t += 250) { const v = f(); if (v) return v; await sleep(250); } return null; };
  const id = new URLSearchParams(location.search).get('v');
  const tidy = s => (s || '').replace(/\s+/g, ' ').trim();
  if (!id) return 'STATUS not_a_video_page ' + location.host;

  // The title appears before the rest of the page. Wait until it belongs to this video.
  const flexy = await until(() => { const f = document.querySelector('ytd-watch-flexy'); return f && f.getAttribute('video-id') === id && document.querySelector('ytd-watch-metadata h1') ? f : null; }, 15000);
  const shown = e => !!e && e.getClientRects().length > 0;
  const wall = [...document.querySelectorAll('ytd-player-error-message-renderer, yt-playability-error-supported-renderers, .ytp-error')].find(shown);
  if (wall) return 'STATUS stopped_by_youtube ' + tidy(wall.innerText).slice(0, 300);
  if (!flexy) return 'STATUS page_not_ready ' + document.title;
  document.querySelector('video')?.pause();

  const rows = () => [...document.querySelectorAll('transcript-segment-view-model, ytd-transcript-segment-renderer')];
  if (!rows().length) {
    const more = await until(() => document.querySelector('ytd-watch-metadata #description-inline-expander #expand, ytd-watch-metadata ytd-text-inline-expander #expand'), 8000);
    more?.click();
    const button = await until(() => document.querySelector('ytd-watch-metadata ytd-video-description-transcript-section-renderer button, ytd-video-description-transcript-section-renderer button'), 8000);
    if (!button) return 'STATUS no_transcript_button (the video probably has no captions)';
    button.click();
    if (!await until(() => rows().length, 15000)) return 'STATUS transcript_did_not_load';
  }
  // Long transcripts can arrive in pieces. Wait until the count stops growing.
  for (let last = -1, same = 0; same < 3;) { const n = rows().length; same = n === last ? same + 1 : 0; last = n; await sleep(400); }

  const secs = s => s.split(':').reduce((a, b) => a * 60 + Number(b), 0);
  const seen = new Set(), parts = [];
  for (const r of rows()) {
    const raw = r.innerText || r.textContent || '';
    const time = (raw.match(/\b\d{1,2}(?::\d{2}){1,2}\b/) || [])[0];
    if (!time) continue;
    const old = r.querySelector('.segment-text');
    // Drop the timestamp and the spoken form of it ("1 minute, 5 seconds") that YouTube adds for screen readers.
    const text = tidy(old ? old.textContent : raw.split('\n').map(tidy).filter(l => l && l !== time && !/^\d+ (hour|minute|second)s?(, \d+ (minute|second)s?)*$/.test(l)).join(' '));
    const key = time + '|' + text;
    if (text && !seen.has(key)) { seen.add(key); parts.push([secs(time), text]); }
  }
  if (!parts.length) return 'STATUS layout_changed (rows found but not readable)';
  const clock = s => { const h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60, p = n => String(n).padStart(2, '0'); return (h ? h + ':' : '') + p(m) + ':' + p(s % 60); };
  const lines = []; let start = null, buf = [];
  for (const [t, x] of parts) { if (start !== null && t - start >= 30) { lines.push(`[${clock(start)}] ${buf.join(' ')}`); start = null; buf = []; } if (start === null) start = t; buf.push(x); }
  lines.push(`[${clock(start)}] ${buf.join(' ')}`);
  const len = Math.round(document.querySelector('#movie_player')?.getDuration?.() || 0);
  return [`STATUS ok segments=${parts.length} last=${clock(parts.at(-1)[0])} video_length=${len ? clock(len) : 'unknown'}`,
    `https://www.youtube.com/watch?v=${id}`,
    `TITLE ${tidy(document.querySelector('ytd-watch-metadata h1')?.innerText)}`,
    `CHANNEL ${tidy(document.querySelector('ytd-watch-metadata ytd-channel-name a')?.innerText)}`,
    `INFO ${tidy(document.querySelector('ytd-watch-info-text')?.innerText)}`, '', ...lines].join('\n');
})()
