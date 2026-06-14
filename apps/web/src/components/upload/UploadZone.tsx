"use client";

import { useCallback, useRef, useState } from "react";
import { clsx } from "clsx";

interface UploadZoneProps {
  onFileSelected: (file: File) => void;
  disabled?: boolean;
}

export function UploadZone({ onFileSelected, disabled }: UploadZoneProps) {
  const [dragging, setDragging] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  const handleFile = useCallback(
    (file: File) => {
      if (file.type.startsWith("video/") || file.name.match(/\.(mp4|mov|avi|mkv|webm)$/i)) {
        onFileSelected(file);
      }
    },
    [onFileSelected],
  );

  const onDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setDragging(false);
      const file = e.dataTransfer.files[0];
      if (file) handleFile(file);
    },
    [handleFile],
  );

  return (
    <div
      data-testid="upload-zone"
      onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
      onDragLeave={() => setDragging(false)}
      onDrop={onDrop}
      onClick={() => !disabled && inputRef.current?.click()}
      className={clsx(
        "flex flex-col items-center justify-center gap-4 rounded-2xl border-2 border-dashed p-16 cursor-pointer transition-colors",
        {
          "border-sky-400 bg-sky-950/20": dragging,
          "border-zinc-700 hover:border-zinc-500 bg-zinc-900/40": !dragging,
          "opacity-50 cursor-not-allowed": disabled,
        },
      )}
    >
      <div className="text-5xl">🎬</div>
      <div className="text-center">
        <p className="text-lg font-medium text-zinc-200">
          Arraste um vídeo ou clique para selecionar
        </p>
        <p className="text-sm text-zinc-500 mt-1">
          MP4, MOV, AVI, MKV, WebM — qualquer tamanho
        </p>
      </div>
      <input
        ref={inputRef}
        type="file"
        accept="video/*"
        className="hidden"
        onChange={(e) => {
          const file = e.target.files?.[0];
          if (file) handleFile(file);
        }}
      />
    </div>
  );
}
