const messagesEl = document.getElementById("messages");
const inputEl = document.getElementById("input");
const sendBtn = document.getElementById("send");
const loadingEl = document.getElementById("loading");

let SESSION_ID = localStorage.getItem("session_id");
if (!SESSION_ID) {
  SESSION_ID = crypto.randomUUID ? crypto.randomUUID() : String(Date.now());
  localStorage.setItem("session_id", SESSION_ID);
}

function addMessage(kind, text, sources) {
  const div = document.createElement("div");
  div.className = "msg " + kind;
  div.textContent = text;
  if (sources && sources.length) {
    const s = document.createElement("div");
    s.className = "sources";
    s.textContent = "Sources: " + sources.map(x => x.document + " #" + x.chunk_index).join(", ");
    div.appendChild(s);
  }
  messagesEl.appendChild(div);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

async function callApi(message) {
  if (USE_MOCK) {
    await new Promise(r => setTimeout(r, 600));
    return { answer: "(mock) You asked: " + message, sources: [], handoff: false };
  }
  const res = await fetch(API_BASE + "/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: SESSION_ID, message: message }),
  });
  if (!res.ok) throw new Error("HTTP " + res.status);
  return await res.json();
}

async function sendMessage() {
  const text = inputEl.value.trim();
  if (!text) return;
  addMessage("user", text);
  inputEl.value = "";
  sendBtn.disabled = true;
  loadingEl.hidden = false;
  try {
    const data = await callApi(text);
    addMessage(data.handoff ? "handoff" : "bot", data.answer, data.sources);
    if (data.handoff) {
      addMessage("handoff", "A human agent will contact you soon.");
    }
  } catch (err) {
    addMessage("error", "Something went wrong. Please try again.");
  } finally {
    loadingEl.hidden = true;
    sendBtn.disabled = false;
    inputEl.focus();
  }
}

sendBtn.addEventListener("click", sendMessage);
inputEl.addEventListener("keydown", (e) => {
  if (e.key === "Enter") sendMessage();
});
addMessage("bot", "Hi! How can I help you today?");
