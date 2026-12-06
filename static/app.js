const urlInput = document.getElementById("urlInput");
const nameInput = document.getElementById("nameInput");
const formatSelect = document.getElementById("formatSelect");
const errBox = document.getElementById("err");
const jobList = document.getElementById("jobList");
const dlBtn = document.getElementById("dlBtn");
const folderBtn = document.getElementById("folderBtn");

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str;
  return div.innerHTML;
}

async function loadBrand() {
  const res = await fetch("/api/meta");
  const meta = await res.json();
  document.getElementById("title").textContent = `${meta.app} v${meta.version}`;
  document.getElementById("footer").innerHTML =
    `Built by <strong>${escapeHtml(meta.author)}</strong> (@${escapeHtml(meta.handle)}) &middot; ` +
    `<a href="${escapeHtml(meta.repo)}" target="_blank">GitHub</a>`;
}

async function submitLink() {
  const url = urlInput.value.trim();
  const filename = nameInput.value.trim();
  const format = formatSelect.value;
  if (!url) return;
  errBox.textContent = "";

  const res = await fetch("/api/download", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url, filename, format })
  });

  const data = await res.json();
  if (!res.ok) {
    errBox.textContent = data.error || "Failed to start download.";
    return;
  }

  urlInput.value = "";
  nameInput.value = "";
  refreshJobs();
}

async function openFolder() {
  await fetch("/api/open-downloads", { method: "POST" });
}

async function sendAction(action, id = "") {
  await fetch("/api/job-action", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ action, id })
  });
  refreshJobs();
}

function buildControls(job) {
  const id = escapeHtml(job.id);
  if (job.status === "running" || job.status === "queued") {
    return `
      <button class="ctrl-btn" data-action="pause" data-id="${id}">Pause</button>
      <button class="ctrl-btn danger" data-action="cancel" data-id="${id}">Cancel</button>
    `;
  }
  if (job.status === "paused") {
    return `
      <button class="ctrl-btn" data-action="resume" data-id="${id}">Resume</button>
      <button class="ctrl-btn danger" data-action="cancel" data-id="${id}">Cancel</button>
    `;
  }
  return `<button class="ctrl-btn" data-action="dismiss" data-id="${id}" title="Dismiss">&times;</button>`;
}

async function refreshJobs() {
  const res = await fetch("/api/jobs");
  const data = await res.json();
  const finishedStatuses = new Set(["done", "error", "cancelled"]);
  const finishedCount = data.jobs.filter(j => finishedStatuses.has(j.status)).length;

  const clearBar = finishedCount > 1
    ? `<div class="clear-bar"><button class="clear-btn" data-action="clear">Clear finished (${finishedCount})</button></div>`
    : "";

  jobList.innerHTML = clearBar + data.jobs.map(job => {
    const pct = Number(job.progress) || 0;
    const label = job.filename ? `${job.filename}.${job.format}` : job.url;

    return `
      <div class="job-card">
        <div class="job-top">
          <div class="job-title" title="${escapeHtml(job.url)}">
            <span class="job-fmt">${escapeHtml(job.format)}</span>${escapeHtml(label)}
          </div>
          <div class="job-actions">
            <span class="badge ${escapeHtml(job.status)}">${escapeHtml(job.status)}</span>
            ${buildControls(job)}
          </div>
        </div>
        <div class="progress-track">
          <div class="progress-fill ${escapeHtml(job.status)}" style="width: ${pct}%"></div>
        </div>
        <div class="job-meta">
          <span class="job-log" title="${escapeHtml(job.log)}">${escapeHtml(job.log)}</span>
          <span>${pct}%</span>
        </div>
      </div>
    `;
  }).join("");
}

jobList.addEventListener("click", e => {
  const btn = e.target.closest("[data-action]");
  if (btn) sendAction(btn.dataset.action, btn.dataset.id || "");
});

dlBtn.addEventListener("click", submitLink);
folderBtn.addEventListener("click", openFolder);
[urlInput, nameInput].forEach(el => {
  el.addEventListener("keydown", e => {
    if (e.key === "Enter") submitLink();
  });
});

loadBrand();
refreshJobs();
setInterval(refreshJobs, 1200);