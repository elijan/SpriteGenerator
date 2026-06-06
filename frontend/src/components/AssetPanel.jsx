import { useRef } from "react";
import { uploadAsset } from "../api";

export default function AssetPanel({ assets, selectedId, onSelect, onUploaded }) {
  const inputRef = useRef();

  async function handleFile(e) {
    const file = e.target.files[0];
    if (!file) return;
    const asset = await uploadAsset(file);
    onUploaded(asset);
  }

  return (
    <aside className="w-64 bg-gray-900 border-r border-gray-800 flex flex-col h-full shrink-0">
      <div className="p-4 border-b border-gray-800">
        <h2 className="text-sm font-semibold text-gray-400 uppercase tracking-wider mb-3">Assets</h2>
        <button
          onClick={() => inputRef.current.click()}
          className="w-full py-2 px-3 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-medium transition-colors"
        >
          + Upload Image
        </button>
        <input ref={inputRef} type="file" accept="image/*" className="hidden" onChange={handleFile} />
      </div>

      <div className="flex-1 overflow-y-auto p-2">
        {assets.length === 0 && (
          <p className="text-gray-600 text-sm text-center mt-8">No assets yet</p>
        )}
        {assets.map((asset) => (
          <button
            key={asset.id}
            onClick={() => onSelect(asset)}
            className={`w-full flex items-center gap-3 p-2 rounded-lg mb-1 text-left transition-colors ${
              selectedId === asset.id
                ? "bg-indigo-900/60 border border-indigo-600"
                : "hover:bg-gray-800"
            }`}
          >
            <img
              src={asset.s3_url}
              alt={asset.name}
              className="w-10 h-10 object-contain rounded bg-gray-800"
            />
            <span className="text-sm text-gray-200 truncate">{asset.name}</span>
          </button>
        ))}
      </div>
    </aside>
  );
}
