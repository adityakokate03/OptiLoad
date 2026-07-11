/* Shared chrome behaviors used across every dashboard page. */

function initTheme() {
  const saved = localStorageSafeGet("optiload-theme") || "dark";
  document.documentElement.setAttribute("data-theme", saved);
  const toggle = document.querySelector("[data-theme-toggle]");
  if (toggle) {
    toggle.textContent = saved === "dark" ? "☀" : "☾";
    toggle.addEventListener("click", () => {
      const current = document.documentElement.getAttribute("data-theme");
      const next = current === "dark" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", next);
      toggle.textContent = next === "dark" ? "☀" : "☾";
      localStorageSafeSet("optiload-theme", next);
    });
  }
}

/* In-memory fallback so this still works in contexts where localStorage
   is unavailable; on a normal browser deployment localStorage persists
   the preference across visits. */
const _memoryStore = {};
function localStorageSafeGet(key) {
  try { return window.localStorage.getItem(key) ?? _memoryStore[key] ?? null; }
  catch (e) { return _memoryStore[key] ?? null; }
}
function localStorageSafeSet(key, value) {
  try { window.localStorage.setItem(key, value); } catch (e) {}
  _memoryStore[key] = value;
}

function markActiveNav() {
  const path = window.location.pathname.split("/").pop() || "index.html";
  document.querySelectorAll(".sidebar-nav a[data-page]").forEach((a) => {
    if (a.dataset.page === path) a.classList.add("active");
  });
}

async function requireAuth() {
  try {
    const data = await API.get("/auth/me");
    renderUserChip(data.user);
    return data.user;
  } catch (e) {
    window.location.href = "login.html";
    return null;
  }
}

function renderUserChip(user) {
  document.querySelectorAll("[data-user-initial]").forEach((el) => {
    el.textContent = user.name ? user.name.trim()[0].toUpperCase() : "U";
  });
  document.querySelectorAll("[data-user-name]").forEach((el) => {
    el.textContent = user.name;
  });
  if (user.role === "admin") {
    document.querySelectorAll("[data-admin-only]").forEach((el) => el.style.display = "");
  }
}

async function wireLogout() {
  document.querySelectorAll("[data-logout]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      try {
        await API.post("/auth/logout");
      } catch (e) { /* ignore */ }
      window.location.href = "login.html";
    });
  });
}

function fmtNumber(n, decimals = 1) {
  if (n === null || n === undefined) return "-";
  return Number(n).toLocaleString(undefined, { maximumFractionDigits: decimals });
}

function timeAgo(isoString) {
  if (!isoString) return "-";
  const diffMs = Date.now() - new Date(isoString + (isoString.endsWith("Z") ? "" : "Z")).getTime();
  const mins = Math.floor(diffMs / 60000);
  if (mins < 1) return "just now";
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  const days = Math.floor(hrs / 24);
  return `${days}d ago`;
}

document.addEventListener("DOMContentLoaded", () => {
  initTheme();
  markActiveNav();
  wireLogout();
});
