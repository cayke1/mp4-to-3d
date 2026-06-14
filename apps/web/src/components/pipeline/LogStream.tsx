"use client";

import { useEffect, useRef } from "react";
import { clsx } from "clsx";
import type { LogEntry } from "@/types";

const TAG_COLORS: Record<string, string> = {
  "[FFMPEG]": "text-yellow-400",
  "[COLMAP]": "text-blue-400",
  "[NERF]": "text-purple-400",
  "[EXPORT]": "text-orange-400",
  "[UPLOAD]": "text-cyan-400",
  "[VIEWER]": "text-green-400",
  "[JOB]": "text-sky-400",
};

function colorizeMessage(message: string) {
  for (const [tag, color] of Object.entries(TAG_COLORS)) {
    if (message.startsWith(tag)) {
      return (
        <>
          <span className={clsx("font-bold", color)}>{tag}</span>
          <span className="text-zinc-300">{message.slice(tag.length)}</span>
        </>
      );
    }
  }
  return <span className="text-zinc-400">{message}</span>;
}

interface LogStreamProps {
  entries: LogEntry[];
}

export function LogStream({ entries }: LogStreamProps) {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [entries.length]);

  return (
    <div className="h-56 overflow-y-auto rounded-lg bg-zinc-950 p-3 font-mono text-xs leading-relaxed border border-zinc-800">
      {entries.length === 0 && (
        <span className="text-zinc-600">Aguardando logs...</span>
      )}
      {entries.map((entry, i) => (
        <div
          key={i}
          className={clsx("flex gap-2", { "text-red-400": entry.error })}
        >
          <span className="shrink-0 text-zinc-600">
            {new Date(entry.timestamp).toLocaleTimeString()}
          </span>
          <span>{colorizeMessage(entry.message)}</span>
        </div>
      ))}
      <div ref={bottomRef} />
    </div>
  );
}
