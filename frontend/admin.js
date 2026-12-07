function fillTable(tableId, rows, cols) {
  const tbody = document.querySelector("#" + tableId + " tbody");
  tbody.innerHTML = "";
  rows.forEach(r => {
    const tr = document.createElement("tr");
    cols.forEach(c => {
      const td = document.createElement("td");
      td.textContent = r[c] === null || r[c] === undefined ? "" : String(r[c]);
      tr.appendChild(td);
    });
    tbody.appendChild(tr);
  });
}

async function getJson(path) {
  const res = await fetch(API_BASE + path);
  if (!res.ok) throw new Error("HTTP " + res.status);
  return await res.json();
}

async function loadAll() {
  try {
    fillTable("docs", await getJson("/api/documents"), ["id", "filename", "status", "uploaded_at"]);
    fillTable("handoffs", await getJson("/api/admin/handoffs"), ["id", "session_id", "question", "status", "created_at"]);
    fillTable("messages", await getJson("/api/admin/messages?limit=50"), ["id", "session_id", "role", "content", "created_at"]);
  } catch (err) {
    document.getElementById("upload-status").textContent = "Could not load data: " + err.message;
  }
}

document.getElementById("upload").addEventListener("click", async () => {
  const file = document.getElementById("file").files[0];
  const status = document.getElementById("upload-status");
  if (!file) { status.textContent = "Choose a PDF first"; return; }
  const form = new FormData();
  form.append("file", file);
  status.textContent = "Uploading...";
  try {
    const res = await fetch(API_BASE + "/api/documents/upload", { method: "POST", body: form });
    if (!res.ok) throw new Error("HTTP " + res.status);
    const data = await res.json();
    status.textContent = "Uploaded: " + data.filename + " (" + data.chunks + " chunks)";
    loadAll();
  } catch (err) {
    status.textContent = "Upload failed: " + err.message;
  }
});

loadAll();
