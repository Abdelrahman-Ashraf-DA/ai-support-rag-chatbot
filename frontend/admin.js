(() => {
  const cfg = window.APP_CONFIG || { USE_MOCK: true, API_BASE: "http://localhost:8000" };
  const docsEl = document.getElementById("documents");
  const handoffsEl = document.getElementById("handoffs");
  const messagesEl = document.getElementById("admin-messages");
  const refreshBtn = document.getElementById("refresh-btn");
  const uploadForm = document.getElementById("upload-form");
  const uploadStatus = document.getElementById("upload-status");
  const fileInput = document.getElementById("pdf-file");

  async function api(path, options = {}) {
    const res = await fetch(`${cfg.API_BASE}${path}`, options);
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
    return data;
  }

  function escapeHtml(value) {
    return String(value ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;");
  }

  function renderTable(container, rows, columns, emptyText) {
    if (!rows || rows.length === 0) {
      container.innerHTML = `<div class="empty">${escapeHtml(emptyText)}</div>`;
      return;
    }
    const thead = `<tr>${columns.map((c) => `<th>${escapeHtml(c.label)}</th>`).join("")}</tr>`;
    const tbody = rows.map((row) => {
      const tds = columns.map((c) => `<td>${escapeHtml(c.value(row))}</td>`).join("");
      return `<tr>${tds}</tr>`;
    }).join("");
    container.innerHTML = `<table><thead>${thead}</thead><tbody>${tbody}</tbody></table>`;
  }

  async function loadAll() {
    try {
      const [docs, handoffs, messages] = await Promise.all([
        api("/api/documents"),
        api("/api/admin/handoffs"),
        api("/api/admin/messages?limit=50"),
      ]);

      renderTable(docsEl, docs, [
        { label: "ID", value: (r) => r.id },
        { label: "Filename", value: (r) => r.filename },
        { label: "Status", value: (r) => r.status },
        { label: "Uploaded", value: (r) => r.uploaded_at || "" },
      ], "No documents yet.");

      renderTable(handoffsEl, handoffs, [
        { label: "ID", value: (r) => r.id },
        { label: "Session", value: (r) => r.session_id },
        { label: "Question", value: (r) => r.question },
        { label: "Status", value: (r) => r.status },
        { label: "Created", value: (r) => r.created_at || "" },
      ], "No handoffs.");

      renderTable(messagesEl, messages, [
        { label: "ID", value: (r) => r.id },
        { label: "Session", value: (r) => r.session_id },
        { label: "Role", value: (r) => r.role },
        { label: "Content", value: (r) => (r.content || "").slice(0, 160) },
        { label: "Created", value: (r) => r.created_at || "" },
      ], "No messages yet.");
    } catch (err) {
      docsEl.innerHTML = `<div class="error-text">Failed to load: ${escapeHtml(err.message)}</div>`;
      handoffsEl.innerHTML = docsEl.innerHTML;
      messagesEl.innerHTML = docsEl.innerHTML;
    }
  }

  uploadForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const file = fileInput.files && fileInput.files[0];
    if (!file) {
      uploadStatus.textContent = "Choose a PDF file first.";
      return;
    }
    const form = new FormData();
    form.append("file", file);
    uploadStatus.textContent = "Uploading...";
    try {
      const data = await api("/api/documents/upload", { method: "POST", body: form });
      uploadStatus.textContent = `Uploaded ${data.filename} (chunks: ${data.chunks}, status: ${data.status}).`;
      fileInput.value = "";
      await loadAll();
    } catch (err) {
      uploadStatus.textContent = `Upload failed: ${err.message}`;
    }
  });

  refreshBtn.addEventListener("click", loadAll);
  loadAll();
})();
