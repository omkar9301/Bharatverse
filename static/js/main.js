/* ═══════════════════════════════════════════════════════════
   BharatVerse — main.js
   Handles: navbar scroll, search autocomplete, chatbot,
            interest pills, reveal animations
═══════════════════════════════════════════════════════════ */

const API = {
  get:  (path)       => fetch(`/api${path}`).then(r => r.json()),
  post: (path, body) => fetch(`/api${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body)
  }).then(r => r.json()),
};

/* ── Navbar scroll effect ─────────────────────────────────── */
const navbar = document.getElementById('navbar');
window.addEventListener('scroll', () => {
  navbar?.classList.toggle('scrolled', window.scrollY > 40);
}, { passive: true });

/* ── Hamburger menu ───────────────────────────────────────── */
document.getElementById('navHamburger')?.addEventListener('click', () => {
  document.querySelector('.nav-links')?.classList.toggle('open');
  document.querySelector('.nav-actions')?.classList.toggle('open');
});

/* ── Global Search Autocomplete ───────────────────────────── */
(function initSearch() {
  const input    = document.getElementById('globalSearch');
  const dropdown = document.getElementById('searchDropdown');
  if (!input || !dropdown) return;

  let debounceTimer;
  const TYPE_ICON = { state: '🗺️', food: '🍛', monument: '🏛️', festival: '🎊', tourist_place: '🌿' };

  input.addEventListener('input', () => {
    clearTimeout(debounceTimer);
    const q = input.value.trim();
    if (q.length < 2) { dropdown.classList.remove('open'); return; }

    debounceTimer = setTimeout(async () => {
      const res = await API.get(`/suggest?q=${encodeURIComponent(q)}`);
      if (!res.success || !res.data.length) { dropdown.classList.remove('open'); return; }

      dropdown.innerHTML = res.data.map(item => `
        <div class="search-item" onclick="navigateTo('${item.type}','${item.id}')">
          <span>${TYPE_ICON[item.type] || '📍'}</span>
          <span style="flex:1">${item.label}</span>
          <span class="search-item-type">${item.type.replace('_',' ')}</span>
        </div>
      `).join('');
      dropdown.classList.add('open');
    }, 250);
  });

  input.addEventListener('keydown', e => {
    if (e.key === 'Enter') {
      const q = input.value.trim();
      if (q) window.location.href = `/explore?q=${encodeURIComponent(q)}`;
    }
    if (e.key === 'Escape') dropdown.classList.remove('open');
  });

  document.addEventListener('click', e => {
    if (!input.contains(e.target) && !dropdown.contains(e.target))
      dropdown.classList.remove('open');
  });
})();

function navigateTo(type, id) {
  if (type === 'state') window.location.href = `/state/${id}`;
  else window.location.href = `/state/${id}`;  // expand per phase
}

/* ── Reveal on scroll ──────────────────────────────────────── */
(function initReveal() {
  const observer = new IntersectionObserver(entries => {
    entries.forEach(e => { if (e.isIntersecting) { e.target.classList.add('visible'); } });
  }, { threshold: 0.12 });
  document.querySelectorAll('.reveal').forEach(el => observer.observe(el));
})();

/* ── Interest Pills ────────────────────────────────────────── */
(function initInterestPills() {
  const pills    = document.querySelectorAll('.interest-pill');
  const resultsEl= document.getElementById('interestResults');
  if (!pills.length) return;

  pills.forEach(pill => {
    pill.addEventListener('click', async () => {
      pills.forEach(p => p.classList.remove('active'));
      pill.classList.add('active');

      const tag = pill.dataset.tag;
      if (!resultsEl) return;
      resultsEl.classList.add('visible');
      resultsEl.innerHTML = '<div class="loading-spinner"></div>';

      const res = await API.get(`/recommend/interest?tag=${tag}`);
      if (!res.success) { resultsEl.innerHTML = '<p>Could not load results.</p>'; return; }

      const { states } = res.data;
      resultsEl.innerHTML = `
        <h3 style="font-family:var(--font-display);font-size:1.3rem;color:var(--gold-light);margin-bottom:1rem;">
          Top states for <em>${tag}</em>
        </h3>
        <div class="interest-grid">
          ${states.map(s => `
            <div class="card" onclick="window.location='/state/${s.id}'">
              <div class="card-img-placeholder">${stateEmoji(s.id)}</div>
              <div class="card-body">
                <div class="card-tag">${s.tags?.[0] || tag}</div>
                <div class="card-title">${s.name}</div>
                <div class="card-sub">${s.description?.slice(0,90) || ''}…</div>
              </div>
            </div>
          `).join('')}
        </div>
      `;
    });
  });
})();

/* ── Trending strip (homepage) ─────────────────────────────── */
async function loadTrending() {
  const container = document.getElementById('trendingStrip');
  if (!container) return;

  const res = await API.get('/trending?n=10');
  if (!res.success) return;

  container.innerHTML = res.data.map(s => `
    <div class="state-chip" onclick="window.location='/state/${s.id}'">
      <div class="chip-symbol">${stateEmoji(s.id)}</div>
      <div class="chip-name">${s.name}</div>
      <div class="chip-region">${s.region}</div>
      <div class="chip-tags">
        ${(s.tags || []).slice(0,3).map(t => `<span class="chip-tag">${t}</span>`).join('')}
      </div>
    </div>
  `).join('');
}
loadTrending();

/* ── Chatbot ───────────────────────────────────────────────── */
(function initChatbot() {
  const trigger   = document.getElementById('chatbotTrigger');
  const window_   = document.getElementById('chatbotWindow');
  const closeBtn  = document.getElementById('chatClose');
  const input     = document.getElementById('chatInput');
  const sendBtn   = document.getElementById('chatSend');
  const messages  = document.getElementById('chatMessages');
  const welcome   = document.getElementById('chatbotWelcome');
  const welcomeX  = document.getElementById('welcomeClose');
  const sugsEl    = document.getElementById('chatSuggestions');

  if (!trigger) return;

  let isOpen      = false;
  let history     = [];
  const stateCtx  = document.body.dataset.stateId || '';

  // Show welcome bubble after 5s
  setTimeout(() => {
    if (!isOpen && welcome) welcome.classList.remove('hidden');
  }, 5000);
  // Auto-hide after 10s
  setTimeout(() => welcome?.classList.add('hidden'), 15000);
  welcomeX?.addEventListener('click', () => welcome?.classList.add('hidden'));

  // If on a state page, set context-aware placeholder
  if (stateCtx && input) {
    const stateName = document.title.split('—')[0]?.trim() || stateCtx;
    input.placeholder = `Ask about ${stateName}…`;
  }

  trigger.addEventListener('click', () => {
    isOpen = !isOpen;
    window_?.classList.toggle('open', isOpen);
    welcome?.classList.add('hidden');
    if (isOpen) {
      loadSuggestions();
      setTimeout(() => input?.focus(), 100);
    }
  });

  closeBtn?.addEventListener('click', () => {
    isOpen = false;
    window_?.classList.remove('open');
  });

  sendBtn?.addEventListener('click', sendMessage);
  input?.addEventListener('keydown', e => {
    if (e.key === 'Enter') sendMessage();
  });

  async function loadSuggestions() {
    if (!sugsEl) return;
    const param = stateCtx ? `state=${stateCtx}` : 'page=home';
    const res   = await API.get(`/chat/suggestions?${param}`);
    if (!res.success) return;
    sugsEl.innerHTML = res.data.suggestions.map(s =>
      `<button class="chat-suggestion-btn" onclick="sendPreset(this)">${s}</button>`
    ).join('');
  }

  window.sendPreset = function(btn) {
    if (input) input.value = btn.textContent;
    sendMessage();
  };

  async function sendMessage() {
    const text = input?.value.trim();
    if (!text || text.length === 0) return;
    if (input) input.value = '';

    appendMsg('user', text);
    history.push({ role: 'user', content: text });

    const typing = appendTyping();

    try {
      const res = await API.post('/chat/message', {
        message:        text,
        state_context:  stateCtx,
        history:        history.slice(-6),
      });
      typing.remove();
      const answer = res.data?.answer || 'Sorry, I could not process that.';
      appendMsg('assistant', answer);
      history.push({ role: 'assistant', content: answer });
    } catch {
      typing.remove();
      appendMsg('assistant', '🙏 Sorry, something went wrong. Please try again.');
    }
    messages?.scrollTo({ top: messages.scrollHeight, behavior: 'smooth' });
  }

  function appendMsg(role, text) {
    const div = document.createElement('div');
    div.className = `chat-msg ${role}`;
    div.innerHTML = `<p>${text}</p>`;
    messages?.appendChild(div);
    messages?.scrollTo({ top: messages.scrollHeight, behavior: 'smooth' });
    return div;
  }

  function appendTyping() {
    const div = document.createElement('div');
    div.className = 'chat-typing';
    div.innerHTML = '<span></span><span></span><span></span>';
    messages?.appendChild(div);
    messages?.scrollTo({ top: messages.scrollHeight, behavior: 'smooth' });
    return div;
  }
})();

/* ── Sentiment loader (state/detail pages) ─────────────────── */
async function loadSentiment(entityId, entityType, containerId) {
  const container = document.getElementById(containerId);
  if (!container) return;

  // Use dummy reviews for demo; replace with real DB fetch in Phase 5
  const sampleReviews = [
    { review_text: `Absolutely incredible, one of the best experiences in ${entityId}!` },
    { review_text: `Good place, worth visiting once.` },
    { review_text: `A bit overcrowded but the ${entityType} itself is great.` },
    { review_text: `Overrated and expensive. Not worth the hype.` },
    { review_text: `Beautiful and culturally rich experience!` },
  ];

  const res = await API.post('/sentiment/batch', { reviews: sampleReviews });
  if (!res.success) return;

  const agg  = res.data.aggregate;
  const pos  = agg.positive_pct || 0;
  const neg  = agg.negative_pct || 0;
  const neu  = 100 - pos - neg;
  const label= agg.overall_label || 'neutral';
  const emoji= { positive: '😊', neutral: '😐', negative: '😞' }[label];

  container.innerHTML = `
    <div class="sentiment-bar">
      <div class="sentiment-label">
        <span>Community Sentiment ${emoji} <strong style="color:var(--ivory)">${label}</strong></span>
        <span>${agg.total} reviews</span>
      </div>
      <div class="sentiment-track">
        <div class="sentiment-pos" style="width:${pos}%"></div>
        <div class="sentiment-neu" style="width:${neu}%"></div>
        <div class="sentiment-neg" style="width:${neg}%"></div>
      </div>
      <div style="display:flex;gap:1rem;margin-top:0.4rem;font-size:0.7rem;color:var(--text-muted)">
        <span>✅ ${pos.toFixed(0)}% positive</span>
        <span>😐 ${neu.toFixed(0)}% neutral</span>
        <span>❌ ${neg.toFixed(0)}% negative</span>
      </div>
    </div>
  `;
}

/* ── Category tabs (state detail page) ─────────────────────── */
function initCategoryTabs() {
  const tabs   = document.querySelectorAll('.cat-tab');
  const panels = document.querySelectorAll('.category-panel');
  if (!tabs.length) return;

  tabs.forEach(tab => {
    tab.addEventListener('click', () => {
      tabs.forEach(t => t.classList.remove('active'));
      panels.forEach(p => p.classList.remove('active'));
      tab.classList.add('active');
      const target = document.getElementById(`panel-${tab.dataset.tab}`);
      target?.classList.add('active');
    });
  });
}
initCategoryTabs();

/* ── Dashboard section nav ─────────────────────────────────── */
function initDashboard() {
  const navItems = document.querySelectorAll('.dash-nav-item');
  const sections = document.querySelectorAll('.dash-section');
  if (!navItems.length) return;

  navItems.forEach(item => {
    item.addEventListener('click', () => {
      navItems.forEach(n => n.classList.remove('active'));
      sections.forEach(s => s.classList.remove('active'));
      item.classList.add('active');
      document.getElementById(`dash-${item.dataset.section}`)?.classList.add('active');
    });
  });
}
initDashboard();

/* ── State emoji map ───────────────────────────────────────── */
function stateEmoji(id) {
  const map = {
    maharashtra:'🌆', rajasthan:'🏜️', kerala:'🌴', tamil_nadu:'🛕',
    gujarat:'🦁', west_bengal:'🎨', uttar_pradesh:'🕌', karnataka:'☕',
    punjab:'🏅', himachal_pradesh:'🏔️', goa:'🏖️', odisha:'☀️',
    madhya_pradesh:'🐯', assam:'🦏', telangana:'🫙', uttarakhand:'🏕️',
    bihar:'🪔', andhra_pradesh:'🌶️', nagaland:'🎺', meghalaya:'🌧️',
    sikkim:'🐼', manipur:'💧', arunachal_pradesh:'🌄', mizoram:'🎋',
    tripura:'🏯', jharkhand:'💎', chhattisgarh:'🌾', haryana:'🌻',
  };
  return map[id] || '📍';
}

/* ── Helpers exposed globally ───────────────────────────────── */
window.BV = { API, loadSentiment, stateEmoji };
