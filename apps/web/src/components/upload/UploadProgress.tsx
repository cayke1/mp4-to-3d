"use client";

interface UploadProgressProps {
  percent: number;
  label?: string;
}

export function UploadProgress({ percent, label = "Enviando vídeo..." }: UploadProgressProps) {
  const clamped = Math.min(100, Math.max(0, percent));
  return (
    <div className="w-full space-y-2">
      <div className="flex justify-between text-sm text-zinc-400">
        <span>{label}</span>
        <span>{clamped.toFixed(0)}%</span>
      </div>
      <div className="h-2 rounded-full bg-zinc-800 overflow-hidden">
        <div
          className="h-full rounded-full bg-sky-500 transition-all duration-300"
          style={{ width: `${clamped}%` }}
        />
      </div>
    </div>
  );
}
