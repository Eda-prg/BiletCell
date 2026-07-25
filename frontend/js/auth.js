/* ============================================================
   BiletCell — Auth Manager & Utilities
   ============================================================ */

const authManager = {
  getUser() {
    try { return JSON.parse(localStorage.getItem('user')); } catch { return null; }
  },
  getToken() { return localStorage.getItem('access_token'); },
  isLoggedIn() { return !!this.getToken(); },
  getRole() { return this.getUser()?.role || null; },

  saveAuth(data) {
    localStorage.setItem('access_token', data.access_token);
    localStorage.setItem('refresh_token', data.refresh_token);
    localStorage.setItem('user', JSON.stringify(data.user));
  },

  logout() {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('user');
    localStorage.removeItem('selected_seats');
    localStorage.removeItem('current_event');
    localStorage.removeItem('current_order');
    window.location.href = '/index.html';
  },

  requireAuth(redirectUrl) {
    if (!this.isLoggedIn()) {
      localStorage.setItem('redirect_after_login', redirectUrl || window.location.href);
      window.location.href = '/index.html';
      return false;
    }
    return true;
  },

  requireRole(...roles) {
    const role = this.getRole();
    if (!roles.includes(role)) {
      showToast('Bu sayfaya erişim yetkiniz yok', 'error');
      setTimeout(() => window.location.href = '/events.html', 1500);
      return false;
    }
    return true;
  },
};

/* ─── Navbar Render ──────────────────────────────────────────── */
function renderNavbar(activePage = '') {
  const user = authManager.getUser();
  const role = user?.role;

  const roleClass = role === 'ADMIN' ? 'role-admin' : role === 'ORGANIZER' ? 'role-organizer' : 'role-customer';
  const roleLabel = role === 'ADMIN' ? 'Admin' : role === 'ORGANIZER' ? 'Organizatör' : 'Müşteri';
  const initial = user ? user.name[0].toUpperCase() : '?';

  const dashHref = role === 'ADMIN' ? '/admin/dashboard.html'
    : role === 'ORGANIZER' ? '/organizer/dashboard.html' : '/my-tickets.html';

  document.getElementById('navbar').innerHTML = `
    <a href="/events.html" class="navbar-brand">
      <div class="brand-icon">🎫</div>
      Bilet<span>Cell</span>
    </a>
    <nav>
      <ul class="navbar-nav" id="navLinks">
        <li><a href="/events.html" ${activePage === 'events' ? 'class="active"' : ''}>Etkinlikler</a></li>
        ${user ? `<li><a href="${dashHref}" ${activePage === 'dashboard' ? 'class="active"' : ''}>
          ${role === 'ADMIN' ? '⚙️ Admin Panel' : role === 'ORGANIZER' ? '📊 Organizatör' : '🎟️ Biletlerim'}
        </a></li>` : ''}
      </ul>
    </nav>
    <div class="navbar-actions">
      ${user ? `
        <div class="user-badge" onclick="toggleUserMenu()">
          <div class="user-avatar">${initial}</div>
          <div>
            <div style="font-size:0.8rem;font-weight:600">${user.name}</div>
            <span class="role-badge ${roleClass}">${roleLabel}</span>
          </div>
        </div>
        <button class="btn btn-ghost btn-sm" onclick="authManager.logout()">Çıkış</button>
      ` : `
        <button class="btn btn-primary btn-sm" onclick="openLoginModal()">Giriş Yap</button>
      `}
    </div>
  `;
}

/* ─── Toast Notifications ────────────────────────────────────── */
function showToast(message, type = 'info') {
  let container = document.getElementById('toast-container');
  if (!container) {
    container = document.createElement('div');
    container.id = 'toast-container';
    container.className = 'toast-container';
    document.body.appendChild(container);
  }
  const icons = { success: '✅', error: '❌', info: 'ℹ️', warning: '⚠️' };
  const toast = document.createElement('div');
  toast.className = `toast toast-${type}`;
  toast.innerHTML = `<span>${icons[type]}</span><span>${message}</span>`;
  container.appendChild(toast);
  setTimeout(() => toast.remove(), 4000);
}

/* ─── Loading ────────────────────────────────────────────────── */
function showLoading(msg = 'Yükleniyor...') {
  let el = document.getElementById('global-loading');
  if (!el) {
    el = document.createElement('div');
    el.id = 'global-loading';
    el.className = 'loading-overlay';
    el.innerHTML = `<div class="spinner"></div><p style="color:var(--tc-text-muted);font-size:0.9rem">${msg}</p>`;
    document.body.appendChild(el);
  }
  el.style.display = 'flex';
}
function hideLoading() {
  const el = document.getElementById('global-loading');
  if (el) el.style.display = 'none';
}

/* ─── Formatters ─────────────────────────────────────────────── */
function formatDate(dateStr) {
  if (!dateStr) return '-';
  const d = new Date(dateStr);
  return d.toLocaleDateString('tr-TR', { day: 'numeric', month: 'long', year: 'numeric', hour: '2-digit', minute: '2-digit' });
}
function formatDateShort(dateStr) {
  if (!dateStr) return '-';
  const d = new Date(dateStr);
  return d.toLocaleDateString('tr-TR', { day: 'numeric', month: 'short', year: 'numeric' });
}
function formatPrice(amount) {
  return new Intl.NumberFormat('tr-TR', { style: 'currency', currency: 'TRY' }).format(amount);
}

const CATEGORY_MAP = {
  CONCERT: { label: 'Konser', icon: '🎵', class: 'badge-concert' },
  THEATRE: { label: 'Tiyatro', icon: '🎭', class: 'badge-theatre' },
  SPORTS: { label: 'Spor', icon: '⚽', class: 'badge-sports' },
  FESTIVAL: { label: 'Festival', icon: '🎪', class: 'badge-festival' },
  STANDUP: { label: 'Stand-up', icon: '🎤', class: 'badge-standup' },
  CONFERENCE: { label: 'Konferans', icon: '💼', class: 'badge-conference' },
  OTHER: { label: 'Diğer', icon: '🎟️', class: 'badge-concert' },
};
const STATUS_MAP = {
  ON_SALE: { label: 'Satışta', class: 'badge-on-sale' },
  UPCOMING: { label: 'Yakında', class: 'badge-upcoming' },
  SOLD_OUT: { label: 'Tükendi', class: 'badge-sold-out' },
  DONE: { label: 'Tamamlandı', class: 'badge-sold-out' },
  CANCELLED: { label: 'İptal', class: 'badge-sold-out' },
};

/* ─── Session Storage Helpers ────────────────────────────────── */
const storage = {
  set: (key, val) => sessionStorage.setItem(key, JSON.stringify(val)),
  get: (key) => { try { return JSON.parse(sessionStorage.getItem(key)); } catch { return null; } },
  clear: (key) => sessionStorage.removeItem(key),
};
