import { useEffect, useState } from "react";
import { getJob } from "../api";

export default function SpriteViewer({ jobId }) {
  const [data, setData] = useState(null);

  useEffect(() => {
    if (!jobId) return;
    let active = true;

    async function poll() {
      const res = await getJob(jobId);
      if (active) {
        setData(res);
        if (res.job.status === "running" || res.job.status === "pending") {
          setTimeout(poll, 4000);
        }
      }
    }
    poll();
    return () => { active = false; };
  }, [jobId]);

  if (!data) return null;
  const { job, results } = data;

  return (
    <div className="bg-gray-900 rounded-xl border border-gray-800 p-6 space-y-6">
      <div className="flex items-center justify-between">
        <h3 className="text-lg font-semibold text-gray-100">Job #{job.id} Results</h3>
        <span className="text-xs text-gray-500">
          {job.completed_at ? new Date(job.completed_at).toLocaleTimeString() : "In progress…"}
        </span>
      </div>

      {job.status === "failed" && (
        <div className="p-4 rounded-lg bg-red-900/20 border border-red-800 text-red-400 text-sm">
          {job.error}
        </div>
      )}

      {results.map((r) => (
        <div key={r.id} className="space-y-3">
          <h4 className="text-sm font-semibold text-gray-400 uppercase tracking-wider">
            Direction: {r.direction}
          </h4>

          {/* View image */}
          {r.view_url && (
            <div>
              <p className="text-xs text-gray-500 mb-1">Character view</p>
              <img
                src={r.view_url}
                alt={`view ${r.direction}`}
                className="h-32 object-contain rounded-lg bg-gray-800 border border-gray-700"
              />
            </div>
          )}

          {/* Sprite sheet */}
          {r.sprite_url && (
            <div>
              <p className="text-xs text-gray-500 mb-1">Sprite sheet</p>
              <div className="overflow-x-auto rounded-lg bg-black border border-gray-700 p-2">
                <img
                  src={r.sprite_url}
                  alt={`sprite ${r.direction}`}
                  className="h-24 max-w-none"
                  style={{ imageRendering: "pixelated" }}
                />
              </div>
              <a
                href={r.sprite_url}
                download
                className="inline-block mt-2 text-xs text-indigo-400 hover:text-indigo-300"
              >
                ↓ Download
              </a>
            </div>
          )}

          {!r.view_url && !r.sprite_url && (
            <p className="text-sm text-gray-600">Processing…</p>
          )}
        </div>
      ))}

      {results.length === 0 && job.status !== "failed" && (
        <p className="text-gray-600 text-sm">Pipeline is running, results will appear here…</p>
      )}
    </div>
  );
}
