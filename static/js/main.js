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
  const routes = {
    state:         `/state/${id}`,
    food:          `/food/${id}`,
    monument:      `/monument/${id}`,
    festival:      `/explore?q=${encodeURIComponent(id.replace(/_/g, ' '))}`,
    tourist_place: `/explore?q=${encodeURIComponent(id.replace(/_/g, ' '))}`,
  };
  window.location.href = routes[type] || `/explore?q=${encodeURIComponent(id.replace(/_/g, ' '))}`;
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

  // 1. Try to load real user reviews for this entity
  let reviews = [];
  let isReal  = false;
  try {
    const rr = await API.get(`/reviews?entity_id=${encodeURIComponent(entityId)}&entity_type=${encodeURIComponent(entityType)}`);
    if (rr.success && rr.data.count >= 3) {
      reviews = rr.data.reviews.map(r => ({ review_text: r.review_text }));
      isReal  = true;
    }
  } catch(e) {}

  // 2. Fall back to synthetic reviews when real data is scarce
  if (!isReal) {
    const urlMap = {
      state:    `/states/${entityId}`,
      food:     `/states/food/${entityId}`,
      monument: `/states/monument/${entityId}`,
      festival: `/states/festival/${entityId}`,
    };
    let popularityScore = 7.5;
    try {
      const entityRes = await API.get(urlMap[entityType] || `/states/${entityId}`);
      if (entityRes.success && entityRes.data) {
        popularityScore = entityRes.data.popularity_score || 7.5;
      }
    } catch(e) {}

    const score = parseFloat(popularityScore) || 7.5;
    const positiveReviews = [
      `The ${entityId.replace(/_/g,' ')} experience was absolutely breathtaking. Highly recommend!`,
      `One of the best things I experienced during my India trip. Truly unforgettable.`,
      `Exceeded all my expectations. The culture and beauty here is unmatched.`,
      `Stunning, authentic and deeply moving. A must-visit for every traveller.`,
      `I came back twice just to experience this again. Simply incredible.`,
      `World-class experience. Nothing quite like it anywhere else in India.`,
    ];
    const neutralReviews = [
      `Decent experience overall. Worth visiting once but not extraordinary.`,
      `Good but could be better. The crowds made it hard to enjoy fully.`,
      `Nice place, met my expectations but didn't go beyond them.`,
      `Okay visit. Some parts were great, others felt a bit lacking.`,
      `Reasonable experience for the price. Not the best, not the worst.`,
    ];
    const negativeReviews = [
      `Disappointed honestly. Overcrowded and not well maintained.`,
      `Overrated based on the hype. Expected much more.`,
      `The experience was let down by poor facilities and rude staff.`,
      `Not worth the long journey. Would not recommend to others.`,
    ];

    let posCount, neuCount, negCount;
    if (score >= 9)        { posCount=7; neuCount=2; negCount=1; }
    else if (score >= 7.5) { posCount=6; neuCount=3; negCount=1; }
    else if (score >= 6)   { posCount=4; neuCount=4; negCount=2; }
    else                   { posCount=2; neuCount=4; negCount=4; }

    reviews = [
      ...positiveReviews.slice(0, posCount).map(t => ({ review_text: t })),
      ...neutralReviews .slice(0, neuCount).map(t => ({ review_text: t })),
      ...negativeReviews.slice(0, negCount).map(t => ({ review_text: t })),
    ];
  }

  const res = await API.post('/sentiment/batch', { reviews });
  if (!res.success) return;

  const agg   = res.data.aggregate;
  const pos   = agg.positive_pct || 0;
  const neg   = agg.negative_pct || 0;
  const neu   = 100 - pos - neg;
  const label = agg.overall_label || 'neutral';
  const emoji = { positive: '😊', neutral: '😐', negative: '😞' }[label];
  const reviewCount = isReal ? reviews.length : Math.round((parseFloat(reviews.length) || 10) * 1.4);
  const sourceLabel = isReal ? `${reviewCount} reviews` : `~${reviewCount} estimated`;

  container.innerHTML = `
    <div class="sentiment-bar">
      <div class="sentiment-label">
        <span>Community Sentiment ${emoji} <strong style="color:var(--ivory)">${label}</strong></span>
        <span>${sourceLabel}</span>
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

/* ── Review widget (reusable across all detail pages + modal) ── */
const reviewWidget = (function () {
  const _state = {};   // keyed by widgetId

  function _buildHTML(wid, placeholder) {
    return `
      <button onclick="BV.reviewWidget.toggle('${wid}')"
              style="font-size:0.82rem;padding:0.45rem 1.1rem;
                     border:1px solid var(--border-gold);border-radius:20px;
                     color:var(--gold-light);background:transparent;
                     cursor:pointer;font-family:var(--font-body)">
        ✍️ Write a Review
      </button>
      <div id="${wid}__form" style="display:none;margin-top:1rem;
                                     background:rgba(255,255,255,0.04);
                                     border:1px solid var(--border);
                                     border-radius:var(--radius-md);padding:1.25rem">
        <div id="${wid}__auth" style="display:none;font-size:0.82rem;
                                       color:var(--text-muted);margin-bottom:0.75rem">
          <a href="/login" style="color:var(--saffron)">Sign in</a> to submit a review.
        </div>
        <div id="${wid}__inputs">
          <div style="margin-bottom:0.9rem">
            <div style="font-size:0.78rem;color:var(--text-muted);margin-bottom:0.4rem">
              Your Rating
            </div>
            <div id="${wid}__stars" style="display:flex;gap:4px">
              ${[1,2,3,4,5].map(n =>
                `<span onclick="BV.reviewWidget.setRating('${wid}',${n})"
                       style="font-size:1.6rem;cursor:pointer;opacity:0.35;
                              transition:opacity 0.15s;color:var(--text-muted)">★</span>`
              ).join('')}
            </div>
          </div>
          <textarea id="${wid}__text" rows="3"
                    placeholder="${placeholder || 'Share your experience…'}"
                    style="width:100%;background:var(--bg-surface);
                           border:1px solid var(--border);
                           border-radius:var(--radius-sm);padding:0.65rem 0.85rem;
                           color:var(--ivory);font-family:var(--font-body);
                           font-size:0.85rem;resize:vertical;outline:none;
                           box-sizing:border-box"></textarea>
          <div style="display:flex;align-items:center;gap:0.75rem;margin-top:0.75rem">
            <button id="${wid}__btn" onclick="BV.reviewWidget.submit('${wid}')"
                    style="padding:0.5rem 1.25rem;background:var(--saffron);
                           color:#fff;border-radius:20px;font-size:0.82rem;
                           font-weight:600;font-family:var(--font-body);
                           cursor:pointer;border:none">
              Submit Review
            </button>
            <span id="${wid}__msg" style="font-size:0.8rem;color:var(--text-muted)"></span>
          </div>
        </div>
      </div>`;
  }

  return {
    init(containerId, entityId, entityType, entityName, sentimentContainerId) {
      const c = document.getElementById(containerId);
      if (!c) return;
      _state[containerId] = {
        rating: 0, entityId, entityType, entityName,
        sentimentId: sentimentContainerId || ''
      };
      c.innerHTML = _buildHTML(containerId,
        `Share your experience with ${entityName}…`);
    },

    async toggle(wid) {
      const form = document.getElementById(wid + '__form');
      if (!form) return;
      const opening = form.style.display === 'none';
      form.style.display = opening ? 'block' : 'none';
      if (!opening) return;
      try {
        const res  = await fetch('/api/auth/me');
        const data = await res.json();
        if (!data.success) {
          document.getElementById(wid + '__auth').style.display   = 'block';
          document.getElementById(wid + '__inputs').style.display = 'none';
        }
      } catch(e) {}
    },

    setRating(wid, val) {
      if (_state[wid]) _state[wid].rating = val;
      document.querySelectorAll(`#${wid}__stars span`).forEach((s, i) => {
        s.style.opacity = i < val ? '1'              : '0.35';
        s.style.color   = i < val ? 'var(--gold-light)' : 'var(--text-muted)';
      });
    },

    async submit(wid) {
      const s   = _state[wid];
      const msg = document.getElementById(wid + '__msg');
      const txt = (document.getElementById(wid + '__text')?.value || '').trim();
      if (!s || s.rating === 0) { msg.textContent = 'Please select a rating.';          return; }
      if (txt.length < 10)      { msg.textContent = 'Review must be at least 10 characters.'; return; }

      const btn = document.getElementById(wid + '__btn');
      btn.disabled = true; btn.textContent = 'Submitting…'; msg.textContent = '';

      const res  = await fetch('/api/auth/review', {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          entity_id:   s.entityId,
          entity_type: s.entityType,
          entity_name: s.entityName,
          rating:      s.rating,
          review_text: txt,
        }),
      });
      const data = await res.json();

      if (data.success) {
        document.getElementById(wid + '__form').innerHTML =
          `<div style="color:var(--gold-light);font-size:0.88rem;padding:0.5rem 0">
             ✅ Thank you! Your review has been submitted.
           </div>`;
        if (s.sentimentId)
          BV.loadSentiment(s.entityId, s.entityType, s.sentimentId);
      } else {
        msg.textContent = data.error || 'Submission failed. Please try again.';
        btn.disabled = false; btn.textContent = 'Submit Review';
      }
    }
  };
})();

/* ── Log a page view (fire-and-forget) ─────────────────────── */
function logView(entityId, entityType, entityName) {
  fetch('/api/auth/history', {
    method:  'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ entity_id: entityId, entity_type: entityType,
                           entity_name: entityName }),
  }).catch(() => {});   // silently ignore 401 when not logged in
}

/* ── Save / unsave button ──────────────────────────────────── */
async function initSaveButton(containerId, entityId, entityType, entityName) {
  const c = document.getElementById(containerId);
  if (!c) return;

  let isSaved = false;
  try {
    const res  = await fetch(
      `/api/auth/is_saved?entity_id=${encodeURIComponent(entityId)}&entity_type=${encodeURIComponent(entityType)}`
    );
    const data = await res.json();
    if (data.success) isSaved = data.data.saved;
  } catch(e) {}

  _renderSaveBtn(c, entityId, entityType, entityName, isSaved);
}

function _renderSaveBtn(c, entityId, entityType, entityName, saved) {
  const safeName = entityName.replace(/'/g, "\\'");
  c.innerHTML = `
    <button onclick="BV._toggleSave('${c.id}','${entityId}','${entityType}','${safeName}')"
            style="display:inline-flex;align-items:center;gap:0.4rem;
                   font-size:0.82rem;padding:0.45rem 1.1rem;
                   border:1px solid ${saved ? 'var(--saffron)' : 'var(--border)'};
                   border-radius:20px;
                   color:${saved ? 'var(--saffron)' : 'var(--text-muted)'};
                   background:${saved ? 'var(--saffron-dim)' : 'transparent'};
                   cursor:pointer;font-family:var(--font-body);transition:all 0.2s">
      🔖 ${saved ? 'Saved' : 'Save'}
    </button>`;
}

async function _toggleSave(containerId, entityId, entityType, entityName) {
  const c   = document.getElementById(containerId);
  if (!c) return;
  const btn    = c.querySelector('button');
  const saving = !btn.textContent.includes('Saved');

  const res  = await fetch('/api/auth/save', {
    method:  'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ entity_id: entityId, entity_type: entityType,
                           entity_name: entityName,
                           action: saving ? 'save' : 'unsave' }),
  });
  if (res.status === 401) {
    window.location.href = '/login?next=' + encodeURIComponent(window.location.pathname);
    return;
  }
  const data = await res.json();
  if (data.success) _renderSaveBtn(c, entityId, entityType, entityName, saving);
}

/* ── Helpers exposed globally ───────────────────────────────── */
window.BV = { API, loadSentiment, stateEmoji, reviewWidget,
              logView, initSaveButton, _toggleSave };