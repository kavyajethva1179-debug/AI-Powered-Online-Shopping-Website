// Global NexaCart Storefront Interactions: Sticky Header, Live Search, Toast Helper, Validation ARIA Sync
window.NEXACART = window.NEXACART || {};

window.NEXACART.getCsrfToken = () => {
  const meta = document.querySelector('meta[name="csrf-token"]');
  return meta ? meta.getAttribute("content") : "";
};

window.NEXACART.showToast = (message, variant = "dark") => {
  const container = document.getElementById("nexacartToastContainer");
  if (!container) return;
  const el = document.createElement("div");
  const bg = variant === "danger" ? "text-bg-danger" : variant === "success" ? "text-bg-success" : "text-bg-dark";
  el.className = `toast align-items-center ${bg} border-0`;
  el.setAttribute("role", "status");
  el.setAttribute("aria-live", "polite");
  el.innerHTML = `
    <div class="d-flex">
      <div class="toast-body">${escapeHtml(message)}</div>
      <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
    </div>`;
  container.appendChild(el);
  if (window.bootstrap?.Toast) {
    const t = new bootstrap.Toast(el, { delay: 3200 });
    t.show();
    el.addEventListener("hidden.bs.toast", () => el.remove());
  }
};

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

document.addEventListener("DOMContentLoaded", () => {
  // Sticky header shadow
  const header = document.querySelector(".site-header");
  if (header) {
    const onScroll = () => header.classList.toggle("is-scrolled", window.scrollY > 12);
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  // Live search suggestions with debounce
  const searchInput = document.getElementById("headerSearchInput");
  const suggestionsBox = document.getElementById("searchSuggestionsBox");
  let debounceTimer;

  if (searchInput && suggestionsBox) {
    const fetchSuggestions = async (q) => {
      if (q.trim().length < 2) {
        suggestionsBox.classList.remove("show");
        suggestionsBox.innerHTML = "";
        return;
      }
      try {
        const res = await fetch(`/api/search-suggestions?q=${encodeURIComponent(q.trim())}`);
        if (!res.ok) return;
        const data = await res.json();
        if (!data.suggestions.length) {
          suggestionsBox.innerHTML = `<div class="p-3 small text-muted">No quick matches. Press Enter for full AI search.</div>`;
          suggestionsBox.classList.add("show");
          return;
        }
        suggestionsBox.innerHTML = data.suggestions
          .map(
            (item) => `
          <a href="${item.url}" class="suggestion-row">
            <img src="${item.image}" alt="${escapeHtml(item.name)}" width="44" height="44">
            <div class="flex-grow-1 min-w-0">
              <div class="fw-semibold text-truncate small">${escapeHtml(item.name)}</div>
              <div class="text-muted" style="font-size: 0.75rem;">${escapeHtml(item.category)}</div>
            </div>
            <div class="fw-bold small tabular-nums">₹${Number(item.price).toFixed(2)}</div>
          </a>`
          )
          .join("");
        suggestionsBox.classList.add("show");
      } catch {
        suggestionsBox.classList.remove("show");
      }
    };

    searchInput.addEventListener("input", (e) => {
      clearTimeout(debounceTimer);
      debounceTimer = setTimeout(() => fetchSuggestions(e.target.value), 220);
    });

    document.addEventListener("click", (e) => {
      if (!searchInput.contains(e.target) && !suggestionsBox.contains(e.target)) {
        suggestionsBox.classList.remove("show");
      }
    });
  }

  // Accessible aria-invalid sync after interaction (blur/invalid/input)
  document.querySelectorAll("input, select, textarea").forEach((el) => {
    if (!el.hasAttribute("aria-invalid")) el.setAttribute("aria-invalid", "false");
  });
  document.addEventListener("blur", (e) => {
    const el = e.target;
    if (el.matches?.("input, select, textarea") && el.willValidate) {
      el.setAttribute("aria-invalid", el.matches(":user-invalid") ? "true" : "false");
    }
  }, true);
  document.addEventListener("input", (e) => {
    const el = e.target;
    if (el.matches?.("input, select, textarea") && el.getAttribute("aria-invalid") === "true") {
      if (el.validity.valid) el.setAttribute("aria-invalid", "false");
    }
  });
  document.addEventListener("invalid", (e) => {
    e.target.setAttribute("aria-invalid", "true");
  }, true);

  // Password unmask toggle buttons
  document.querySelectorAll("[data-password-toggle]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = document.getElementById(btn.dataset.passwordToggle);
      if (!target) return;
      const show = target.type === "password";
      target.type = show ? "text" : "password";
      btn.setAttribute("aria-pressed", show ? "true" : "false");
      btn.innerHTML = show ? '<i class="bi bi-eye-slash"></i>' : '<i class="bi bi-eye"></i>';
    });
  });
});
