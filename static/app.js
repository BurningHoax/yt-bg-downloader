const urlInput = document.getElementById("urlInput");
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
  if (!url) return;
  errBox.textContent = "";

  const res = await fetch("/api/download", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url })
  });

  const data = await res.json();
  if (!res.ok) {
    errBox.textContent = data.error || "Failed to start download.";
    return;
  }

  urlInput.value = "";
  refreshJobs();
}

async function openFolder() {
  await fetch("/api/open-downloads", { method: "POST" });
}

async function refreshJobs() {
  const res = await fetch("/api/jobs");
  const data = await res.json();

  jobList.innerHTML = data.jobs.map(job => {
    const pct = Number(job.progress) || 0;
    return `
      <div class="job-card">
        <div class="job-top">
          <div class="job-url" title="${escapeHtml(job.url)}">${escapeHtml(job.url)}</div>
          <span class="badge ${escapeHtml(job.status)}">${escapeHtml(job.status)}</span>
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

dlBtn.addEventListener("click", submitLink);
folderBtn.addEventListener("click", openFolder);
urlInput.addEventListener("keydown", e => {
  if (e.key === "Enter") submitLink();
});

loadBrand();
refreshJobs();
setInterval(refreshJobs, 1200);