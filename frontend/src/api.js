const BASE = "/api";

export async function getAssets() {
  const r = await fetch(`${BASE}/assets`);
  return r.json();
}

export async function uploadAsset(file) {
  const form = new FormData();
  form.append("file", file);
  const r = await fetch(`${BASE}/assets`, { method: "POST", body: form });
  if (!r.ok) throw new Error("Upload failed");
  return r.json();
}

export async function createJob(assetId, stylePrompt, directions) {
  const r = await fetch(`${BASE}/jobs`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ asset_id: assetId, style_prompt: stylePrompt || null, directions }),
  });
  if (!r.ok) throw new Error("Failed to create job");
  return r.json();
}

export async function getJobs() {
  const r = await fetch(`${BASE}/jobs`);
  return r.json();
}

export async function getJob(id) {
  const r = await fetch(`${BASE}/jobs/${id}`);
  return r.json();
}
