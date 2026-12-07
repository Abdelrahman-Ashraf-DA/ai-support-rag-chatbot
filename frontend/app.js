(() => {
  const cfg = window.APP_CONFIG || { USE_MOCK: true, API_BASE: "http://localhost:8000" };
  const messagesEl = document.getElementById("messages");
  const form = document.getElementById("chat-form");
  const input = document.getElementById("message-input");
  const sendBtn = document.getElementById("send-btn");
  const statusPill = document.getElementById("status-pill");
  const handoffBanner = document.getElementById("handoff-banner");
  const sessionEl = document.getElementById("session-id");
  const apiBaseEl = document.getElementById("api-base");
  const newSessionBtn = document.getElementById("new-session");

  function getSessionId() {
    const key = "acme_session_id";
    let id = localStorage.getItem(key);
    if (!id) {
      id = (crypto.randomUUID ? crypto.randomUUID() : String(Date.now()) + "-" + Math.random().toString(16).slice(2));
      localStorage.setItem(key, id);
    }
    return id;
  }

  let sessionId = getSessionId();
  sessionEl.textContent = sessionId;
  apiBaseEl.textContent = cfg.API_BASE;

  function setStatus(text, isError = false) {
    statusPill.textContent = text;
    statusPill.classList.toggle("error", isError);
  }

  function addMessage(role, text, sources = []) {
    const wrap = document.createElement("div");
    wrap.className = `msg ${role}`;
    const bubble = document.createElement("div");
    bubble.className = "bubble";
    bubble.textContent = text;
    wrap.appendChild(bubble);

    if (role === "bot" && Array.isArray(sources) && sources.length > 0) {
      const srcWrap = document.createElement("div");
      srcWrap.className = "sources";
      sources.forEach((s) => {
        const tag = document.createElement("span");
        tag.className = "source-tag";
        const name = s.document || "source";
        const idx = s.chunk_index !== undefined ? ` #${s.chunk_index}` : "";
        const score = typeof s.score === "number" ? ` (${s.score.toFixed(2)})` : "";
        tag.textContent = `${name}${idx}${score}`;
        srcWrap.appendChild(tag);
      });
      bubble.appendChild(srcWrap);
    }

    messagesEl.appendChild(wrap);
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  function addLoading() {
    const wrap = document.createElement("div");
    wrap.className = "msg bot";
    wrap.id = "loading-msg";
    const bubble = document.createElement("div");
    bubble.className = "bubble";
    bubble.textContent = "Thinking...";
    wrap.appendChild(bubble);
    messagesEl.appendChild(wrap);
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  function removeLoading() {
    const el = document.getElementById("loading-msg");
    if (el) el.remove();
  }

  async function sendMessage(message) {
    const text = message.trim();
    if (!text) return;

    handoffBanner.classList.add("hidden");
    addMessage("user", text);
    input.value = "";
    input.focus();
    sendBtn.disabled = true;
    setStatus("Loading...");
    addLoading();

    try {
      let data;
      if (cfg.USE_MOCK) {
        await new Promise((r) => setTimeout(r, 500));
        data = mockReply(text);
      } else {
        const res = await fetch(`${cfg.API_BASE}/api/chat`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ session_id: sessionId, message: text }),
        });
        if (!res.ok) {
          const err = await res.json().catch(() => ({}));
          throw new Error(err.detail || `HTTP ${res.status}`);
        }
        data = await res.json();
      }

      removeLoading();
      addMessage("bot", data.answer || "(no answer)", data.sources || []);
      if (data.handoff) handoffBanner.classList.remove("hidden");
      setStatus("Ready");
    } catch (err) {
      removeLoading();
      addMessage("bot", `Sorry, something went wrong. ${err.message || "Please try again."}`);
      setStatus("Error", true);
    } finally {
      sendBtn.disabled = false;
    }
  }

  function mockReply(text) {
    const lower = text.toLowerCase();
    if (lower.includes("refund") || lower.includes("human") || lower.includes("order #")) {
      return {
        answer: "I can't take that action. I'll connect you with a human support agent. Contact support@acme.example or call 16000.",
        sources: [],
        handoff: true,
      };
    }
    return {
      answer: "Mock answer: ACME ships within Egypt. Standard shipping is EGP 60 (free over EGP 1500).",
      sources: [{ document: "acme_faq.pdf", chunk_index: 0, score: 0.91 }],
      handoff: false,
    };
  }

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    sendMessage(input.value);
  });

  document.querySelectorAll(".suggestion").forEach((btn) => {
    btn.addEventListener("click", () => sendMessage(btn.dataset.q || btn.textContent));
  });

  newSessionBtn.addEventListener("click", () => {
    localStorage.removeItem("acme_session_id");
    sessionId = getSessionId();
    sessionEl.textContent = sessionId;
    messagesEl.innerHTML = "";
    handoffBanner.classList.add("hidden");
    addMessage("bot", "New session started. How can I help you?");
    setStatus("Ready");
  });

  addMessage("bot", "Hi! I'm the ACME support assistant. Ask me about shipping, returns, payments, or our demo products.");
})();
