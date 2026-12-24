// Floating AI Shopping Assistant Widget
document.addEventListener("DOMContentLoaded", () => {
  const launcher = document.getElementById("aiLauncherBtn");
  const panel = document.getElementById("aiChatPanel");
  const closeBtn = document.getElementById("aiCloseBtn");
  const form = document.getElementById("aiChatForm");
  const input = document.getElementById("aiChatInput");
  const messages = document.getElementById("aiChatMessages");

  if (!launcher || !panel || !form) return;

  const togglePanel = (open) => {
    panel.classList.toggle("open", open);
    launcher.setAttribute("aria-expanded", open ? "true" : "false");
    if (open) input.focus();
  };

  launcher.addEventListener("click", () => togglePanel(!panel.classList.contains("open")));
  closeBtn?.addEventListener("click", () => togglePanel(false));

  document.querySelectorAll("[data-ai-prompt]").forEach((chip) => {
    chip.addEventListener("click", () => {
      input.value = chip.dataset.aiPrompt;
      form.dispatchEvent(new Event("submit", { cancelable: true }));
    });
  });

  const appendMsg = (text, role, products = []) => {
    const bubble = document.createElement("div");
    bubble.className = `ai-msg ${role}`;
    bubble.textContent = text;
    messages.appendChild(bubble);

    if (products.length) {
      const list = document.createElement("div");
      list.className = "d-flex flex-column gap-2 w-100";
      products.forEach((p) => {
        const card = document.createElement("a");
        card.href = p.url;
        card.className = "d-flex align-items-center gap-2 p-2 bg-white border rounded-3 text-decoration-none text-dark";
        card.innerHTML = `
          <img src="${p.image}" alt="" width="44" height="44" style="border-radius:8px;object-fit:cover;">
          <div class="flex-grow-1 min-w-0">
            <div class="fw-semibold small text-truncate">${p.name}</div>
            <div class="text-muted" style="font-size:0.75rem;">₹${Number(p.effective_price).toFixed(2)}</div>
          </div>
          <span class="badge text-bg-dark">View</span>`;
        list.appendChild(card);
      });
      messages.appendChild(list);
    }

    messages.scrollTop = messages.scrollHeight;
  };

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const text = input.value.trim();
    if (!text) return;
    appendMsg(text, "user");
    input.value = "";

    const typing = document.createElement("div");
    typing.className = "ai-msg bot text-muted fst-italic";
    typing.textContent = "Finding best matches...";
    messages.appendChild(typing);
    messages.scrollTop = messages.scrollHeight;

    try {
      const res = await fetch("/api/ai/assistant", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": window.NEXACART.getCsrfToken(),
        },
        body: JSON.stringify({ message: text }),
      });
      const data = await res.json();
      typing.remove();
      appendMsg(data.reply, "bot", data.products || []);
    } catch {
      typing.remove();
      appendMsg("Sorry, I ran into a temporary connection issue. Please try again.", "bot");
    }
  });
});
