import { useState } from "react";
import { createJob } from "../api";

const STYLES = [
  { id: null, name: "Original", desc: "No style change" },
  { id: "chibi", name: "Chibi", desc: "Big head, tiny body", prompt: "Convert to chibi style: oversized head, tiny rounded body, large sparkly eyes, short limbs. Keep pure black background." },
  { id: "cartoon", name: "Flat Cartoon", desc: "Bold outlines, flat colour", prompt: "Convert to flat cartoon style: bold black outlines, solid bright colours, minimal shading. Keep pure black background." },
  { id: "pixel", name: "Pixel Art", desc: "16-bit retro look", prompt: "Convert to 16-bit pixel art style with a limited colour palette and crisp pixel edges. Keep pure black background." },
  { id: "anime", name: "Anime", desc: "Cel-shaded, expressive", prompt: "Convert to anime style: detailed cel-shading, expressive eyes, clean outlines. Keep pure black background." },
];

const ALL_DIRECTIONS = [
  { key: "S", label: "South (Front)" },
  { key: "N", label: "North (Back)" },
  { key: "E", label: "East (Right)" },
  { key: "W", label: "West (Left)" },
  { key: "SE", label: "South-East" },
  { key: "SW", label: "South-West" },
];

export default function GeneratePanel({ asset, onJobCreated }) {
  const [style, setStyle] = useState(null);
  const [directions, setDirections] = useState(["E"]);
  const [loading, setLoading] = useState(false);

  function toggleDir(key) {
    setDirections((prev) =>
      prev.includes(key) ? prev.filter((d) => d !== key) : [...prev, key]
    );
  }

  async function handleGenerate() {
    if (!directions.length) return;
    setLoading(true);
    try {
      const prompt = STYLES.find((s) => s.id === style)?.prompt ?? null;
      const job = await createJob(asset.id, prompt, directions);
      onJobCreated(job);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="bg-gray-900 rounded-xl border border-gray-800 p-6 space-y-6">
      {/* Asset preview */}
      <div className="flex items-center gap-4">
        <img src={asset.s3_url} alt={asset.name} className="w-16 h-16 object-contain rounded-lg bg-gray-800" />
        <div>
          <p className="font-medium text-gray-100">{asset.name}</p>
          <p className="text-xs text-gray-500">Selected character</p>
        </div>
      </div>

      {/* Style picker */}
      <div>
        <h3 className="text-sm font-semibold text-gray-400 uppercase tracking-wider mb-3">Art Style</h3>
        <div className="grid grid-cols-2 gap-2 sm:grid-cols-3 lg:grid-cols-5">
          {STYLES.map((s) => (
            <button
              key={s.id ?? "original"}
              onClick={() => setStyle(s.id)}
              className={`p-3 rounded-lg border text-left transition-colors ${
                style === s.id
                  ? "border-indigo-500 bg-indigo-900/40"
                  : "border-gray-700 hover:border-gray-500 bg-gray-800"
              }`}
            >
              <p className="text-sm font-medium text-gray-100">{s.name}</p>
              <p className="text-xs text-gray-500 mt-0.5">{s.desc}</p>
            </button>
          ))}
        </div>
      </div>

      {/* Direction picker */}
      <div>
        <h3 className="text-sm font-semibold text-gray-400 uppercase tracking-wider mb-3">Directions</h3>
        <div className="flex flex-wrap gap-2">
          {ALL_DIRECTIONS.map((d) => (
            <button
              key={d.key}
              onClick={() => toggleDir(d.key)}
              className={`px-4 py-2 rounded-lg text-sm font-medium border transition-colors ${
                directions.includes(d.key)
                  ? "border-indigo-500 bg-indigo-900/40 text-indigo-300"
                  : "border-gray-700 bg-gray-800 text-gray-400 hover:border-gray-500"
              }`}
            >
              {d.label}
            </button>
          ))}
        </div>
      </div>

      {/* Generate */}
      <button
        onClick={handleGenerate}
        disabled={loading || !directions.length}
        className="w-full py-3 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 disabled:cursor-not-allowed text-white font-semibold transition-colors"
      >
        {loading ? "Queuing…" : "Generate Sprites"}
      </button>
    </div>
  );
}
