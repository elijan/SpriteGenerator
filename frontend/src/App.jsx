import { useEffect, useState } from "react";
import { getAssets, getJobs } from "./api";
import AssetPanel from "./components/AssetPanel";
import GeneratePanel from "./components/GeneratePanel";
import JobList from "./components/JobList";
import SpriteViewer from "./components/SpriteViewer";

export default function App() {
  const [assets, setAssets] = useState([]);
  const [jobs, setJobs] = useState([]);
  const [selectedAsset, setSelectedAsset] = useState(null);
  const [selectedJobId, setSelectedJobId] = useState(null);

  useEffect(() => {
    getAssets().then(setAssets);
    getJobs().then(setJobs);
  }, []);

  function handleUploaded(asset) {
    setAssets((prev) => [asset, ...prev]);
    setSelectedAsset(asset);
  }

  function handleJobCreated(job) {
    setJobs((prev) => [job, ...prev]);
    setSelectedJobId(job.id);
  }

  return (
    <div className="flex h-screen overflow-hidden">
      {/* Left sidebar */}
      <AssetPanel
        assets={assets}
        selectedId={selectedAsset?.id}
        onSelect={setSelectedAsset}
        onUploaded={handleUploaded}
      />

      {/* Main content */}
      <main className="flex-1 overflow-y-auto">
        {/* Header */}
        <header className="sticky top-0 z-10 bg-gray-950/80 backdrop-blur border-b border-gray-800 px-6 py-4">
          <h1 className="text-lg font-bold text-white tracking-tight">⚡ SpriteGen</h1>
        </header>

        <div className="p-6 space-y-6 max-w-4xl mx-auto">
          {selectedAsset ? (
            <GeneratePanel asset={selectedAsset} onJobCreated={handleJobCreated} />
          ) : (
            <div className="rounded-xl border border-dashed border-gray-700 p-16 text-center text-gray-500">
              <p className="text-4xl mb-4">🎮</p>
              <p className="text-lg font-medium text-gray-400">Upload or select a character to get started</p>
              <p className="text-sm mt-1">Supports PNG, JPG, WebP</p>
            </div>
          )}

          <JobList
            jobs={jobs}
            selectedJobId={selectedJobId}
            onSelect={setSelectedJobId}
          />

          {selectedJobId && <SpriteViewer jobId={selectedJobId} />}
        </div>
      </main>
    </div>
  );
}
