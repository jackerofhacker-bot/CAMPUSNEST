/**
 * CAMPUSNEST 2.0 - Client Application Engine
 * Real-time integration with FastAPI Serverless Backend
 */

const API_BASE = window.location.origin;

// State Store
const state = {
  activeTab: 'explore',
  resources: [],
  selectedResourceForSummary: null,
  summaryMode: 'executive',
  communityPosts: [],
  pyqs: [],
  chatHistory: [
    {
      role: 'assistant',
      content: 'Hello! I am your **CAMPUSNEST AI Tutor**. I am cross-referenced with your verified university course notes and syllabus. Ask me anything about your courses!'
    }
  ]
};

// DOM Initializer
document.addEventListener('DOMContentLoaded', () => {
  setupNavigation();
  loadResources();
  loadMetrics();
  loadCommunityPosts();
});

// Navigation Handling
function setupNavigation() {
  const tabs = document.querySelectorAll('.cn-tab-btn');
  tabs.forEach(tab => {
    tab.addEventListener('click', () => {
      tabs.forEach(t => t.classList.remove('active'));
      tab.classList.add('active');
      const target = tab.dataset.tab;
      showView(target);
    });
  });
}

function showView(viewName) {
  state.activeTab = viewName;
  document.querySelectorAll('.cn-view-panel').forEach(panel => {
    panel.style.display = 'none';
  });
  const activePanel = document.getElementById(`view-${viewName}`);
  if (activePanel) {
    activePanel.style.display = 'block';
  }

  if (viewName === 'pyqs') {
    renderPYQs();
  }
}

// 1. Fetch & Render Resources
async function loadResources() {
  const grid = document.getElementById('resources-grid');
  if (!grid) return;

  grid.innerHTML = `<div style="grid-column: 1/-1; text-align: center; padding: 3rem; color: #94A3B8;">Loading verified academic resources...</div>`;

  try {
    const search = document.getElementById('filter-search')?.value || '';
    const dept = document.getElementById('filter-dept')?.value || '';
    const sem = document.getElementById('filter-sem')?.value || '';
    const docType = document.getElementById('filter-type')?.value || '';
    const sortBy = document.getElementById('filter-sort')?.value || 'popularity';

    const params = new URLSearchParams();
    if (search) params.append('search', search);
    if (dept && dept !== 'All') params.append('department', dept);
    if (sem && sem !== 'All') params.append('semester', sem);
    if (docType && docType !== 'All') params.append('doc_type', docType);
    if (sortBy) params.append('sort_by', sortBy);

    const res = await fetch(`${API_BASE}/api/resources?${params.toString()}`);
    if (!res.ok) throw new Error('Failed to fetch resources');

    const data = await res.json();
    state.resources = data;
    renderResourceCards(data);
    populateSummaryDropdown(data);
  } catch (err) {
    console.error('Resource fetch error:', err);
    grid.innerHTML = `
      <div style="grid-column: 1/-1; text-align: center; padding: 3rem; color: #EF4444;">
        ⚠️ Error connecting to CampusNest API backend. Please ensure the server is running.
      </div>
    `;
  }
}

function renderResourceCards(items) {
  const grid = document.getElementById('resources-grid');
  if (!items || items.length === 0) {
    grid.innerHTML = `
      <div style="grid-column: 1/-1; text-align: center; padding: 4rem; color: #94A3B8; background: #181D32; border-radius: 12px; border: 1px dashed #232B45;">
        <div style="font-size: 2rem; margin-bottom: 0.5rem;">🔍</div>
        <div style="font-size: 1.1rem; font-weight: 700; color: #FFFFFF;">No resources found</div>
        <div style="font-size: 0.85rem; margin-top: 0.25rem;">Try adjusting your search keywords or filter selections.</div>
      </div>
    `;
    return;
  }

  grid.innerHTML = items.map(item => `
    <div class="cn-card">
      <div>
        <div class="cn-card-header">
          <span class="cn-doc-type-badge">${escapeHtml(item.doc_type || 'Notes')}</span>
          <div class="cn-rating">
            ★ <span>${Number(item.rating_avg || 4.5).toFixed(1)}</span>
            <span style="color: #64748B; font-size: 0.75rem;">(${item.rating_count || 1})</span>
          </div>
        </div>
        <h3 class="cn-card-title">${escapeHtml(item.title)}</h3>
        <div class="cn-card-meta">
          <span>📚 ${escapeHtml(item.subject)}</span> &bull; 
          <span>🏛️ ${escapeHtml(item.department)}</span>
        </div>
        <p class="cn-card-desc">${escapeHtml(item.description || 'Verified course study notes prepared according to standard university syllabus.')}</p>
      </div>

      <div>
        <div class="cn-card-footer">
          <div class="cn-stats-group">
            <span>📥 ${item.downloads_count || 0}</span>
            <span>👁️ ${item.views_count || 0}</span>
          </div>
          <div class="cn-card-actions">
            <button class="cn-btn-sm" onclick="launchSummarizer(${item.id})">
              ⚡ Summarize
            </button>
            <a href="${API_BASE}/api/resources/${item.id}/file" class="cn-btn-sm" style="background: #8B5CF6; color: white;" download>
              📥 PDF
            </a>
          </div>
        </div>
      </div>
    </div>
  `).join('');
}

// 2. AI Summarizer
function populateSummaryDropdown(items) {
  const select = document.getElementById('summary-resource-select');
  if (!select) return;
  select.innerHTML = items.map(r => `
    <option value="${r.id}">${escapeHtml(r.title)} (${r.subject})</option>
  `).join('');
}

function launchSummarizer(resourceId) {
  const tabs = document.querySelectorAll('.cn-tab-btn');
  tabs.forEach(t => {
    if (t.dataset.tab === 'summarizer') t.click();
  });
  const select = document.getElementById('summary-resource-select');
  if (select) {
    select.value = resourceId;
  }
  executeSummarize();
}

function setSummaryMode(mode, btn) {
  state.summaryMode = mode;
  document.querySelectorAll('.cn-mode-pill').forEach(p => p.classList.remove('active'));
  btn.classList.add('active');
}

async function executeSummarize() {
  const outputBox = document.getElementById('summary-output');
  outputBox.innerHTML = `
    <div style="text-align: center; padding: 3rem; color: #22D3EE;">
      <div style="font-size: 1.5rem; animation: spin 1s linear infinite;">⚡</div>
      <div style="margin-top: 0.75rem; font-weight: 600;">Generating high-yield academic summary with AI...</div>
    </div>
  `;

  try {
    const resourceId = parseInt(document.getElementById('summary-resource-select')?.value);
    const customText = document.getElementById('summary-custom-text')?.value;

    const payload = {
      mode: state.summaryMode
    };

    if (customText && customText.trim().length > 20) {
      payload.custom_text = customText.trim();
    } else if (resourceId) {
      payload.resource_id = resourceId;
    }

    const res = await fetch(`${API_BASE}/api/ai/summarize`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });

    if (!res.ok) throw new Error('Summarization failed');
    const result = await res.json();
    renderSummaryOutput(result);
  } catch (err) {
    outputBox.innerHTML = `
      <div style="color: #EF4444; padding: 2rem; text-align: center;">
        Failed to generate summary: ${err.message}
      </div>
    `;
  }
}

function renderSummaryOutput(data) {
  const outputBox = document.getElementById('summary-output');
  if (state.summaryMode === 'executive') {
    outputBox.innerHTML = `
      <div style="margin-bottom: 1rem; display: flex; gap: 1rem;">
        <span style="background: rgba(34,211,238,0.15); color: #22D3EE; padding: 4px 10px; border-radius: 6px; font-size: 0.8rem; font-weight: 700;">
          📉 Reduction: ${data.reduction_ratio || '65%'}
        </span>
        <span style="background: rgba(139,92,246,0.15); color: #A78BFA; padding: 4px 10px; border-radius: 6px; font-size: 0.8rem; font-weight: 700;">
          ⏱️ Approx Reading Time: ~2 mins
        </span>
      </div>
      <div style="font-size: 0.95rem; line-height: 1.7; color: #FFFFFF; margin-bottom: 1.25rem;">
        ${escapeHtml(data.summary)}
      </div>
      <h4 style="color: #22D3EE; font-size: 0.9rem; margin-bottom: 0.6rem; text-transform: uppercase; letter-spacing: 0.05em;">Key Takeaways:</h4>
      <ul style="padding-left: 1.2rem; color: #94A3B8; font-size: 0.88rem; display: flex; flex-direction: column; gap: 0.4rem;">
        ${(data.bullet_points || []).map(b => `<li>${escapeHtml(b)}</li>`).join('')}
      </ul>
    `;
  } else if (state.summaryMode === 'cheatsheet') {
    outputBox.innerHTML = `
      <h3 style="color: #22D3EE; margin-bottom: 1rem;">Exam Revision Cheatsheet</h3>
      <div style="display: flex; flex-direction: column; gap: 1rem;">
        <div style="background: #212845; padding: 1rem; border-radius: 10px;">
          <div style="color: #A78BFA; font-weight: 700; margin-bottom: 0.4rem;">🎯 Core Principles</div>
          <ul style="padding-left: 1.2rem; color: #F8FAFC; font-size: 0.88rem;">
            ${(data.core_principles || []).map(p => `<li>${escapeHtml(p)}</li>`).join('')}
          </ul>
        </div>
        <div style="background: rgba(239, 68, 68, 0.1); border: 1px solid rgba(239, 68, 68, 0.3); padding: 1rem; border-radius: 10px;">
          <div style="color: #F87171; font-weight: 700; margin-bottom: 0.4rem;">⚠️ Common Pitfalls & Mistakes</div>
          <ul style="padding-left: 1.2rem; color: #FECACA; font-size: 0.88rem;">
            ${(data.common_mistakes || []).map(m => `<li>${escapeHtml(m)}</li>`).join('')}
          </ul>
        </div>
      </div>
    `;
  } else {
    outputBox.innerHTML = `<pre style="white-space: pre-wrap; font-family: inherit; font-size: 0.9rem; color: #F8FAFC;">${escapeHtml(JSON.stringify(data, null, 2))}</pre>`;
  }
}

// 3. AI Chat Assistant (RAG)
async function sendChatMessage() {
  const input = document.getElementById('chat-input-field');
  const query = input?.value.trim();
  if (!query) return;

  input.value = '';
  const msgContainer = document.getElementById('chat-messages');

  // Append user message
  state.chatHistory.push({ role: 'user', content: query });
  renderChat();

  try {
    const res = await fetch(`${API_BASE}/api/ai/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query })
    });

    if (!res.ok) throw new Error('AI query failed');
    const data = await res.json();

    state.chatHistory.push({
      role: 'assistant',
      content: data.answer,
      citations: data.citations || []
    });

    renderChat();
  } catch (err) {
    state.chatHistory.push({
      role: 'assistant',
      content: `⚠️ Failed to get answer: ${err.message}`
    });
    renderChat();
  }
}

function renderChat() {
  const container = document.getElementById('chat-messages');
  if (!container) return;

  container.innerHTML = state.chatHistory.map(msg => `
    <div class="cn-message ${msg.role}">
      <div style="width: 32px; height: 32px; border-radius: 50%; background: ${msg.role === 'user' ? '#8B5CF6' : '#22D3EE'}; display: flex; align-items: center; justify-content: center; font-size: 0.9rem; flex-shrink: 0; color: #0A0D17; font-weight: bold;">
        ${msg.role === 'user' ? '👤' : '🤖'}
      </div>
      <div>
        <div class="cn-message-bubble">
          ${escapeHtml(msg.content)}
        </div>
        ${msg.citations && msg.citations.length > 0 ? `
          <div class="cn-citation-badge">
            📌 Source: <strong>${escapeHtml(msg.citations[0].doc_title)}</strong> 
            (Confidence: ${(msg.citations[0].confidence || 85).toFixed(1)}%)
          </div>
        ` : ''}
      </div>
    </div>
  `).join('');

  container.scrollTop = container.scrollHeight;
}

// 4. PYQ Vault
function renderPYQs() {
  const pyqContainer = document.getElementById('pyq-grid');
  if (!pyqContainer) return;

  const pyqs = state.resources.filter(r => r.doc_type === 'Question Paper' || (r.title && r.title.toLowerCase().includes('pyq')));
  if (pyqs.length === 0) {
    pyqContainer.innerHTML = `<div style="grid-column: 1/-1; text-align: center; color: #94A3B8; padding: 3rem;">No past year question papers found in this category.</div>`;
    return;
  }

  pyqContainer.innerHTML = pyqs.map(p => `
    <div class="cn-card">
      <div class="cn-card-header">
        <span class="cn-doc-type-badge" style="background: rgba(245, 158, 11, 0.15); color: #F59E0B; border-color: rgba(245, 158, 11, 0.3);">
          📝 Exam Vault
        </span>
        <span style="font-size: 0.78rem; color: #94A3B8; font-weight: 600;">${p.academic_year || '2024'}</span>
      </div>
      <h3 class="cn-card-title">${escapeHtml(p.title)}</h3>
      <div class="cn-card-meta">
        <span>${escapeHtml(p.subject)}</span> &bull; 
        <span>${escapeHtml(p.semester)}</span>
      </div>
      <p class="cn-card-desc">${escapeHtml(p.description || 'Authentic semester end examination question paper.')}</p>
      <div class="cn-card-footer">
        <span style="font-size: 0.8rem; color: #94A3B8;">Verified Faculty Paper</span>
        <a href="${API_BASE}/api/resources/${p.id}/file" class="cn-btn-sm" style="background: #F59E0B; color: #0A0D17; font-weight: 700;" download>
          📥 Download PYQ
        </a>
      </div>
    </div>
  `).join('');
}

// 5. Community Forum
async function loadCommunityPosts() {
  const container = document.getElementById('community-posts-container');
  if (!container) return;

  try {
    const res = await fetch(`${API_BASE}/api/community/posts`);
    if (!res.ok) return;
    const posts = await res.json();
    state.communityPosts = posts;

    container.innerHTML = posts.map(post => `
      <div class="cn-card" style="margin-bottom: 1rem;">
        <div style="display: flex; justify-content: space-between; align-items: flex-start;">
          <div>
            <div style="font-size: 0.78rem; color: #A78BFA; font-weight: 600; margin-bottom: 0.3rem;">
              👤 ${escapeHtml(post.user_name)} &bull; ${escapeHtml(post.subject)}
            </div>
            <h4 style="font-size: 1.1rem; color: white; margin-bottom: 0.5rem;">${escapeHtml(post.title)}</h4>
            <p style="font-size: 0.88rem; color: #94A3B8; line-height: 1.5;">${escapeHtml(post.content)}</p>
          </div>
          <button class="cn-btn-sm" onclick="upvotePost(${post.id})">
            ▲ ${post.upvotes || 0}
          </button>
        </div>
      </div>
    `).join('');
  } catch (err) {
    console.error('Community load error:', err);
  }
}

async function upvotePost(id) {
  try {
    await fetch(`${API_BASE}/api/community/posts/${id}/upvote`, { method: 'POST' });
    loadCommunityPosts();
  } catch (err) {
    console.error(err);
  }
}

// 6. Metrics & Analytics
async function loadMetrics() {
  try {
    const res = await fetch(`${API_BASE}/api/admin/analytics`);
    if (!res.ok) return;
    const m = await res.json();
    
    document.getElementById('metric-total-notes').textContent = m.total_resources || '11+';
    document.getElementById('metric-total-downloads').textContent = m.total_downloads || '1,800+';
    document.getElementById('metric-avg-rating').textContent = (m.platform_rating || 4.8).toFixed(1);
    document.getElementById('metric-active-users').textContent = m.total_users || '450+';
  } catch (err) {
    console.error('Metrics fetch error:', err);
  }
}

// Helper: Escape HTML
function escapeHtml(text) {
  if (!text) return '';
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}
