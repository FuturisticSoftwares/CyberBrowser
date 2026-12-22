(function initCyberBrowserStartPage() {
  'use strict';

  const clockEl = document.getElementById('cb-clock');
  const envEl = document.getElementById('cb-env');
  const formEl = document.getElementById('cb-search-form');
  const engineEl = document.getElementById('cb-engine');
  const pillsWrap = document.getElementById('cb-engine-pills');
  const queryEl = document.getElementById('cb-query');
  const clearBtn = document.getElementById('cb-clear-btn');
  const statusEl = document.getElementById('cb-search-status');
  const recentWrap = document.getElementById('cb-recent-wrap');
  const recentList = document.getElementById('cb-recent-list');
  const recentClear = document.getElementById('cb-recent-clear');

  // Custom Bookmarks Controls (0 hardcoded defaults — 100% user-controlled!)
  const bmToggleAdd = document.getElementById('cb-bm-toggle-add');
  const bmClearAll = document.getElementById('cb-bm-clear-all');
  const bmForm = document.getElementById('cb-bm-form');
  const bmNameIn = document.getElementById('cb-bm-name');
  const bmUrlIn = document.getElementById('cb-bm-url');
  const bmColorIn = document.getElementById('cb-bm-color');
  const bmCancel = document.getElementById('cb-bm-cancel');
  const bmError = document.getElementById('cb-bm-error');
  const bmList = document.getElementById('cb-bm-list');
  const bmEmpty = document.getElementById('cb-bm-empty');
  const bmCount = document.getElementById('cb-bm-count');

  const RECENT_KEY = 'cb_startpage_recent_v25';
  const ENGINE_KEY = 'cb_startpage_engine_v25';
  const BOOKMARKS_KEY = 'cb_user_bookmarks_v25';

  const ENGINES = {
    bing:       { label: 'BING',       url: (q) => `https://www.bing.com/search?q=${encodeURIComponent(q)}`, placeholder: 'Search with Bing or enter any URL (e.g., github.com, 127.0.0.1:8765)...' },
    ddg:        { label: 'DUCKDUCKGO', url: (q) => `https://duckduckgo.com/?q=${encodeURIComponent(q)}`, placeholder: 'Private search with DuckDuckGo or enter any URL...' },
    google:     { label: 'GOOGLE',     url: (q) => `https://www.google.com/search?q=${encodeURIComponent(q)}`, placeholder: 'Search with Google or enter any URL...' },
    github:     { label: 'GITHUB',     url: (q) => `https://github.com/search?q=${encodeURIComponent(q)}`, placeholder: 'Search GitHub repositories, code & security tools...' },
    youtube:    { label: 'YOUTUBE',    url: (q) => `https://www.youtube.com/results?search_query=${encodeURIComponent(q)}`, placeholder: 'Search YouTube videos, tutorials & live streams...' },
    wikipedia:  { label: 'WIKIPEDIA',  url: (q) => `https://en.wikipedia.org/w/index.php?search=${encodeURIComponent(q)}`, placeholder: 'Search Wikipedia encyclopedia articles...' },
    shodan:     { label: 'SHODAN',     url: (q) => `https://www.shodan.io/search?query=${encodeURIComponent(q)}`, placeholder: 'Search Shodan passive internet exposure telemetry...' },
    crtsh:      { label: 'CRT.SH',     url: (q) => `https://crt.sh/?q=${encodeURIComponent(q)}`, placeholder: 'Inspect Certificate Transparency logs for a domain...' },
    virustotal: { label: 'VIRUSTOTAL', url: (q) => `https://www.virustotal.com/gui/search/${encodeURIComponent(q)}`, placeholder: 'Check domain, IPv4, URL or file SHA-256 on VirusTotal...' }
  };

  function resolveTargetUrl(rawInput, engineKey) {
    const raw = String(rawInput || '').trim();
    if (!raw) return '';
    if (/^(https?|file):\/\//i.test(raw)) return raw;
    if (/^(localhost|127\.0\.0\.1)(:\d+)?(\/.*)?$/i.test(raw)) return `http://${raw}`;
    if (!/\s/.test(raw) && (/^([a-z0-9-]+\.)+[a-z]{2,}(:\d+)?(\/.*)?$/i.test(raw) || /^\d{1,3}(\.\d{1,3}){3}(:\d+)?(\/.*)?$/.test(raw))) {
      return `https://${raw}`;
    }
    const spec = ENGINES[engineKey] || ENGINES.bing;
    return spec.url(raw);
  }

  function normalizeBookmarkUrl(raw) {
    const s = String(raw || '').trim();
    if (!s) return '';
    if (/^(https?|file):\/\//i.test(s)) return s;
    if (/^(localhost|127\.0\.0\.1)(:\d+)?(\/.*)?$/i.test(s)) return `http://${s}`;
    if (/^[a-z0-9.-]+\.[a-z]{2,}(:\d+)?(\/.*)?$/i.test(s) || /^\d{1,3}(\.\d{1,3}){3}(:\d+)?(\/.*)?$/.test(s)) {
      return `https://${s}`;
    }
    return '';
  }

  function extractHostLabel(urlStr) {
    try {
      const u = new URL(urlStr);
      return u.protocol === 'file:' ? 'local-file' : (u.host || urlStr);
    } catch (_e) {
      return urlStr.slice(0, 32);
    }
  }

  function loadBookmarks() {
    try {
      const arr = JSON.parse(localStorage.getItem(BOOKMARKS_KEY) || '[]');
      if (!Array.isArray(arr)) return [];
      return arr.filter((b) => b && typeof b.url === 'string' && /^(https?|file):\/\//i.test(b.url)).slice(0, 48);
    } catch (_e) {
      return [];
    }
  }

  function saveBookmarks(arr) {
    try {
      localStorage.setItem(BOOKMARKS_KEY, JSON.stringify(arr.slice(0, 48)));
    } catch (_e) { /* storage disabled */ }
  }

  function renderBookmarks() {
    if (!bmList) return;
    const list = loadBookmarks();
    bmList.textContent = '';
    if (bmCount) bmCount.textContent = `${list.length} SAVED`;
    if (bmEmpty) bmEmpty.hidden = list.length > 0;
    if (bmClearAll) bmClearAll.hidden = list.length === 0;

    list.forEach((bm) => {
      const color = ['cyan', 'emerald', 'violet', 'amber'].includes(bm.color) ? bm.color : 'cyan';
      const item = document.createElement('div');
      item.className = `cb-bm-item cb-bm-item--${color}`;

      const link = document.createElement('a');
      link.className = 'cb-bm-link';
      link.href = bm.url;
      link.title = `${bm.name} — ${bm.url}`;

      const ico = document.createElement('span');
      ico.className = 'cb-bm-ico';
      const initials = String(bm.name || 'BM').replace(/[^a-zA-Z0-9]/g, '').slice(0, 2).toUpperCase() || '★';
      ico.textContent = initials;

      const meta = document.createElement('span');
      meta.className = 'cb-bm-meta';
      const nameEl = document.createElement('span');
      nameEl.className = 'cb-bm-name';
      nameEl.textContent = String(bm.name || 'Bookmark');
      const hostEl = document.createElement('span');
      hostEl.className = 'cb-bm-host';
      hostEl.textContent = extractHostLabel(bm.url);

      meta.appendChild(nameEl);
      meta.appendChild(hostEl);
      link.appendChild(ico);
      link.appendChild(meta);

      const delBtn = document.createElement('button');
      delBtn.type = 'button';
      delBtn.className = 'cb-bm-del';
      delBtn.title = `Remove ${bm.name}`;
      delBtn.setAttribute('aria-label', `Remove bookmark ${bm.name}`);
      delBtn.textContent = '✕';
      delBtn.addEventListener('click', (ev) => {
        ev.preventDefault();
        ev.stopPropagation();
        const next = loadBookmarks().filter((x) => String(x.id) !== String(bm.id));
        saveBookmarks(next);
        renderBookmarks();
      });

      item.appendChild(link);
      item.appendChild(delBtn);
      bmList.appendChild(item);
    });
  }

  function showBmError(msg) {
    if (!bmError) return;
    bmError.textContent = msg;
    bmError.hidden = !msg;
  }

  if (bmToggleAdd && bmForm) {
    bmToggleAdd.addEventListener('click', () => {
      const opening = bmForm.hidden;
      bmForm.hidden = !opening;
      showBmError('');
      if (opening && bmNameIn) bmNameIn.focus();
    });
  }
  if (bmCancel && bmForm) {
    bmCancel.addEventListener('click', () => {
      bmForm.hidden = true;
      bmForm.reset();
      showBmError('');
    });
  }
  if (bmForm) {
    bmForm.addEventListener('submit', (e) => {
      e.preventDefault();
      const name = String(bmNameIn ? bmNameIn.value : '').trim().slice(0, 48);
      const rawUrl = String(bmUrlIn ? bmUrlIn.value : '').trim();
      const normUrl = normalizeBookmarkUrl(rawUrl);
      if (!name) {
        showBmError('Please enter a bookmark name.');
        return;
      }
      if (!normUrl) {
        showBmError('Please enter a valid http://, https://, or domain URL (e.g., github.com).');
        return;
      }
      const color = bmColorIn ? bmColorIn.value : 'cyan';
      const next = loadBookmarks();
      next.push({ id: `bm-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`, name, url: normUrl, color });
      saveBookmarks(next);
      bmForm.reset();
      bmForm.hidden = true;
      showBmError('');
      renderBookmarks();
    });
  }
  if (bmClearAll) {
    bmClearAll.addEventListener('click', () => {
      saveBookmarks([]);
      renderBookmarks();
    });
  }

  function setActiveEngine(key) {
    const k = ENGINES[key] ? key : 'bing';
    if (engineEl) engineEl.value = k;
    if (queryEl) queryEl.placeholder = ENGINES[k].placeholder;
    if (statusEl) statusEl.textContent = `ENGINE: ${ENGINES[k].label} • ENTER TO SEARCH • CTRL+ENTER FOR NEW TAB`;
    if (pillsWrap) {
      pillsWrap.querySelectorAll('.cb-epill').forEach((btn) => {
        const active = btn.getAttribute('data-engine') === k;
        btn.classList.toggle('is-active', active);
        btn.setAttribute('aria-selected', active ? 'true' : 'false');
      });
    }
    try { localStorage.setItem(ENGINE_KEY, k); } catch (_e) { /* storage disabled */ }
  }

  function loadRecent() {
    try {
      const parsed = JSON.parse(localStorage.getItem(RECENT_KEY) || '[]');
      return Array.isArray(parsed) ? parsed.slice(0, 6) : [];
    } catch (_e) {
      return [];
    }
  }

  function saveRecent(query) {
    const clean = String(query || '').trim().slice(0, 72);
    if (!clean) return;
    const list = [clean, ...loadRecent().filter((x) => x.toLowerCase() !== clean.toLowerCase())].slice(0, 6);
    try { localStorage.setItem(RECENT_KEY, JSON.stringify(list)); } catch (_e) { /* ignore */ }
    renderRecent();
  }

  function renderRecent() {
    if (!recentWrap || !recentList) return;
    const items = loadRecent();
    recentList.textContent = '';
    if (!items.length) {
      recentWrap.hidden = true;
      return;
    }
    recentWrap.hidden = false;
    items.forEach((txt) => {
      const chip = document.createElement('button');
      chip.type = 'button';
      chip.className = 'cb-recent-chip';
      chip.textContent = txt;
      chip.addEventListener('click', () => {
        if (queryEl) queryEl.value = txt;
        executeSearch(false);
      });
      recentList.appendChild(chip);
    });
  }

  function executeSearch(openInNewTab) {
    const raw = String(queryEl ? queryEl.value : '').trim();
    if (!raw) {
      if (queryEl) queryEl.focus();
      return;
    }
    const eng = engineEl ? engineEl.value : 'bing';
    const target = resolveTargetUrl(raw, eng);
    if (!target) return;
    saveRecent(raw);
    if (statusEl) statusEl.textContent = `NAVIGATING -> ${target.slice(0, 78)}`;
    if (openInNewTab) {
      const pop = window.open(target, '_blank', 'noopener,noreferrer');
      if (!pop) window.location.assign(target);
    } else {
      window.location.assign(target);
    }
  }

  if (pillsWrap) {
    pillsWrap.addEventListener('click', (e) => {
      const btn = e.target.closest('.cb-epill');
      if (!btn) return;
      setActiveEngine(btn.getAttribute('data-engine'));
      if (queryEl) queryEl.focus();
    });
  }
  if (engineEl) {
    engineEl.addEventListener('change', () => setActiveEngine(engineEl.value));
  }
  if (formEl) {
    formEl.addEventListener('submit', (e) => {
      e.preventDefault();
      executeSearch(false);
    });
  }
  if (queryEl) {
    queryEl.addEventListener('input', () => {
      if (clearBtn) clearBtn.hidden = !queryEl.value;
    });
    queryEl.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
        e.preventDefault();
        executeSearch(true);
      }
    });
  }
  if (clearBtn) {
    clearBtn.addEventListener('click', () => {
      if (queryEl) {
        queryEl.value = '';
        queryEl.focus();
      }
      clearBtn.hidden = true;
    });
  }
  if (recentClear) {
    recentClear.addEventListener('click', () => {
      try { localStorage.removeItem(RECENT_KEY); } catch (_e) { /* ignore */ }
      renderRecent();
    });
  }
  document.addEventListener('keydown', (e) => {
    const tag = document.activeElement && document.activeElement.tagName;
    if (e.key === '/' && tag !== 'INPUT' && tag !== 'TEXTAREA' && !e.ctrlKey && !e.metaKey && !e.altKey) {
      e.preventDefault();
      if (queryEl) {
        queryEl.focus();
        queryEl.select();
      }
    }
  });

  function tick() {
    const d = new Date();
    const loc = d.toTimeString().slice(0, 8);
    const utc = d.toISOString().slice(11, 19);
    if (clockEl) clockEl.textContent = `${loc} LOC • ${utc} UTC`;
  }
  if (envEl) {
    envEl.textContent = `PLATFORM: ${navigator.platform || 'CyberDeckOS'} • ONLINE: ${navigator.onLine ? 'YES' : 'OFFLINE'}`;
  }
  window.addEventListener('online', () => {
    if (envEl) envEl.textContent = `PLATFORM: ${navigator.platform || 'CyberDeckOS'} • ONLINE: YES`;
  });
  window.addEventListener('offline', () => {
    if (envEl) envEl.textContent = `PLATFORM: ${navigator.platform || 'CyberDeckOS'} • ONLINE: OFFLINE`;
  });

  // Rich Multi-Layer Holographic CyberDeck Canvas (3D Horizon Grid + Gyro Radar + Data Streams + Interactive Neural Nodes)
  (function initHoloCanvas() {
    const cv = document.getElementById('cb-bg-canvas');
    if (!cv || !cv.getContext) return;
    const ctx = cv.getContext('2d');
    let w = 0;
    let h = 0;
    const pointer = { x: -999, y: -999 };
    const nodes = [];
    const streams = [];
    const pulses = [];
    const GLYPHS = '0123456789ABCDEF◈◎⬡⚡';

    const resize = () => {
      w = cv.width = window.innerWidth || 1280;
      h = cv.height = window.innerHeight || 720;
      streams.length = 0;
      const colCount = Math.max(18, Math.min(44, Math.floor(w / 42)));
      for (let i = 0; i < colCount; i += 1) {
        streams.push({
          x: (i + 0.5) * (w / colCount) + (Math.random() - 0.5) * 14,
          y: Math.random() * h,
          speed: 1.2 + Math.random() * 2.4,
          len: 5 + Math.floor(Math.random() * 8),
          hue: i % 3 === 0 ? 'emerald' : 'cyan'
        });
      }
    };
    resize();
    window.addEventListener('resize', resize);
    window.addEventListener('mousemove', (ev) => { pointer.x = ev.clientX; pointer.y = ev.clientY; }, { passive: true });
    window.addEventListener('mouseleave', () => { pointer.x = -999; pointer.y = -999; });

    for (let i = 0; i < 64; i += 1) {
      nodes.push({
        x: Math.random() * w,
        y: Math.random() * h,
        vx: (Math.random() - 0.5) * 0.55,
        vy: (Math.random() - 0.5) * 0.55,
        r: 1.4 + Math.random() * 2.2,
        tone: i % 4 === 0 ? 'emerald' : (i % 7 === 0 ? 'violet' : 'cyan')
      });
    }

    let ang = 0;
    let gridOffset = 0;
    let lastTs = 0;
    let frameCount = 0;

    const frame = (ts) => {
      window.requestAnimationFrame(frame);
      if (document.hidden || ts - lastTs < 30) return;
      lastTs = ts;
      frameCount += 1;
      ang += 0.0085;
      gridOffset = (gridOffset + 0.9) % 44;
      ctx.clearRect(0, 0, w, h);

      // 1. Animated 3D Cyber Perspective Grid Horizon at Lower Viewport
      const horizonY = h * 0.66;
      const vpX = w * 0.5;
      ctx.save();
      ctx.strokeStyle = 'rgba(56, 236, 255, 0.13)';
      ctx.lineWidth = 1;
      const vertLines = 18;
      for (let i = -vertLines; i <= vertLines; i += 1) {
        ctx.beginPath();
        ctx.moveTo(vpX + i * 26, horizonY);
        ctx.lineTo(vpX + i * 165, h + 40);
        ctx.stroke();
      }
      for (let row = 0; row < 12; row += 1) {
        const prog = ((row * 44 + gridOffset) / (12 * 44));
        const y = horizonY + Math.pow(prog, 1.9) * (h - horizonY + 30);
        ctx.strokeStyle = `rgba(56, 236, 255, ${(0.04 + prog * 0.18).toFixed(3)})`;
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(w, y);
        ctx.stroke();
      }
      // Glowing horizon energy bar
      const hGrad = ctx.createLinearGradient(0, horizonY, w, horizonY);
      hGrad.addColorStop(0, 'rgba(56,236,255,0)');
      hGrad.addColorStop(0.5, 'rgba(106,255,156,0.28)');
      hGrad.addColorStop(1, 'rgba(56,236,255,0)');
      ctx.strokeStyle = hGrad;
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.moveTo(0, horizonY);
      ctx.lineTo(w, horizonY);
      ctx.stroke();
      ctx.restore();

      // 2. Soft Cascading Holographic Data Streams
      ctx.save();
      ctx.font = '11px monospace';
      for (let i = 0; i < streams.length; i += 1) {
        const st = streams[i];
        st.y += st.speed;
        if (st.y - st.len * 14 > h) st.y = -20;
        for (let k = 0; k < st.len; k += 1) {
          const gy = st.y - k * 14;
          if (gy < -12 || gy > h + 12) continue;
          const alpha = ((1 - k / st.len) * (k === 0 ? 0.34 : 0.15)).toFixed(3);
          ctx.fillStyle = st.hue === 'emerald'
            ? `rgba(106, 255, 156, ${alpha})`
            : `rgba(56, 236, 255, ${alpha})`;
          const ch = GLYPHS[(frameCount + i * 3 + k * 7) % GLYPHS.length];
          ctx.fillText(ch, st.x, gy);
        }
      }
      ctx.restore();

      // 3. Multi-Ring Rotating Holographic Gyroscope & Radar Sweep behind Hero
      const cx = w * 0.5;
      const cy = Math.min(280, h * 0.36);
      ctx.save();
      // Expanding radar sonar ring
      if (frameCount % 95 === 0) pulses.push({ r: 60, a: 0.34 });
      for (let p = pulses.length - 1; p >= 0; p -= 1) {
        const pu = pulses[p];
        pu.r += 2.6;
        pu.a *= 0.986;
        if (pu.a < 0.01 || pu.r > Math.max(w, h) * 0.65) {
          pulses.splice(p, 1);
          continue;
        }
        ctx.strokeStyle = `rgba(56, 236, 255, ${pu.a.toFixed(3)})`;
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.arc(cx, cy, pu.r, 0, Math.PI * 2);
        ctx.stroke();
      }

      // Sweeping radar cone
      ctx.translate(cx, cy);
      ctx.rotate(ang * 1.15);
      const sweepGrad = ctx.createRadialGradient(0, 0, 20, 0, 0, 270);
      sweepGrad.addColorStop(0, 'rgba(56, 236, 255, 0.14)');
      sweepGrad.addColorStop(1, 'rgba(56, 236, 255, 0)');
      ctx.fillStyle = sweepGrad;
      ctx.beginPath();
      ctx.moveTo(0, 0);
      ctx.arc(0, 0, 270, 0, 0.55);
      ctx.closePath();
      ctx.fill();
      ctx.restore();

      // Counter-rotating segmented HUD rings
      ctx.save();
      ctx.strokeStyle = 'rgba(56, 236, 255, 0.22)';
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.arc(cx, cy, 185, ang, ang + Math.PI * 1.25);
      ctx.stroke();

      ctx.strokeStyle = 'rgba(106, 255, 156, 0.2)';
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.arc(cx, cy, 248, -ang * 0.8, -ang * 0.8 + Math.PI * 1.1);
      ctx.stroke();

      ctx.setLineDash([6, 10]);
      ctx.strokeStyle = 'rgba(192, 132, 252, 0.16)';
      ctx.lineWidth = 1.1;
      ctx.beginPath();
      ctx.arc(cx, cy, 325, ang * 0.45, ang * 0.45 + Math.PI * 1.6);
      ctx.stroke();
      ctx.setLineDash([]);
      ctx.restore();

      // 4. Interactive Cyber Neural Constellation
      for (let i = 0; i < nodes.length; i += 1) {
        const n = nodes[i];
        n.x = (n.x + n.vx + w) % w;
        n.y = (n.y + n.vy + h) % h;

        const md = Math.hypot(n.x - pointer.x, n.y - pointer.y);
        if (md < 140 && md > 1) {
          ctx.strokeStyle = `rgba(106, 255, 156, ${((1 - md / 140) * 0.34).toFixed(3)})`;
          ctx.lineWidth = 1;
          ctx.beginPath();
          ctx.moveTo(n.x, n.y);
          ctx.lineTo(pointer.x, pointer.y);
          ctx.stroke();
        }

        ctx.fillStyle = n.tone === 'emerald'
          ? 'rgba(106, 255, 156, 0.72)'
          : (n.tone === 'violet' ? 'rgba(192, 132, 252, 0.72)' : 'rgba(56, 236, 255, 0.72)');
        ctx.beginPath();
        ctx.arc(n.x, n.y, n.r, 0, Math.PI * 2);
        ctx.fill();

        for (let j = i + 1; j < nodes.length; j += 1) {
          const m = nodes[j];
          const d = Math.hypot(n.x - m.x, n.y - m.y);
          if (d < 135) {
            ctx.strokeStyle = `rgba(56, 236, 255, ${((1 - d / 135) * 0.16).toFixed(3)})`;
            ctx.lineWidth = 0.85;
            ctx.beginPath();
            ctx.moveTo(n.x, n.y);
            ctx.lineTo(m.x, m.y);
            ctx.stroke();
          }
        }
      }
    };
    window.requestAnimationFrame(frame);
  })();

  let savedEng = 'bing';
  try { savedEng = localStorage.getItem(ENGINE_KEY) || 'bing'; } catch (_e) { /* ignore */ }
  setActiveEngine(savedEng);
  renderRecent();
  renderBookmarks();
  tick();
  setInterval(tick, 1000);
})();
