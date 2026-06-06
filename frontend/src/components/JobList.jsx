import { useEffect, useState } from "react";
import { getJob } from "../api";

const STATUS_COLOURS = {
  pending:   "bg-yellow-500/20 text-yellow-400 border-yellow-600",
  running:   "bg-blue-500/20 text-blue-400 border-blue-600",
  completed: "bg-green-500/20 text-green-400 border-green-600",
  failed:    "bg-red-500/20 text-red-400 border-red-600",
};

function JobCard({ job: initialJob, onSelect, isSelected }) {
  const [job, setJob] = useState(initialJob);

  useEffect(() => {
    if (job.status === "completed" || job.status === "failed") return;
    const interval = setInterval(async () => {
      const data = await getJob(job.id);
      setJob(data.job);
    }, 4000);
    return () => clearInterval(interval);
  }, [job.id, job.status]);

  const dirs = JSON.parse(job.directions || "[]");

  return (
    <button
      onClick={() => onSelect(job.id)}
      className={`w-full text-left p-4 rounded-xl border transition-colors ${
        isSelected ? "border-indigo-500 bg-indigo-900/20" : "border-gray-800 bg-gray-900 hover:border-gray-700"
      }`}
    >
      <div className="flex items-center justify-between mb-2">
        <span className="text-sm font-medium text-gray-200">Job #{job.id}</span>
        <span className={`text-xs px-2 py-0.5 rounded-full border font-medium ${STATUS_COLOURS[job.status]}`}>
          {job.status}
        </span>
      </div>
      <p className="text-xs text-gray-500">
        Directions: {dirs.join(", ")} {job.style_prompt ? "· Styled" : ""}
      </p>
      {job.status === "running" && (
        <div className="mt-2 h-1 rounded-full bg-gray-800 overflow-hidden">
          <div className="h-full bg-indigo-500 animate-pulse w-2/3" />
        </div>
      )}
      {job.error && <p className="mt-1 text-xs text-red-400 truncate">{job.error}</p>}
    </button>
  );
}

export default function JobList({ jobs, selectedJobId, onSelect }) {
  if (!jobs.length) return null;

  return (
    <div>
      <h3 className="text-sm font-semibold text-gray-400 uppercase tracking-wider mb-3">Jobs</h3>
      <div className="space-y-2">
        {jobs.map((job) => (
          <JobCard
            key={job.id}
            job={job}
            onSelect={onSelect}
            isSelected={job.id === selectedJobId}
          />
        ))}
      </div>
    </div>
  );
}
