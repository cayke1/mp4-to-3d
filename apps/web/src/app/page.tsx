"use client";

import dynamic from "next/dynamic";
import { useAppStore } from "@/store/appStore";
import { useUpload } from "@/hooks/useUpload";
import { useJobProgress } from "@/hooks/useJobProgress";
import { UploadZone } from "@/components/upload/UploadZone";
import { PipelineStatus } from "@/components/pipeline/PipelineStatus";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";

// ModelViewer usa Three.js — só roda no browser
const ModelViewer = dynamic(
  () => import("@/components/viewer/ModelViewer").then((m) => m.ModelViewer),
  { ssr: false },
);

const PHASE_BADGE: Record<string, { label: string; color: "sky" | "green" | "red" | "yellow" | "zinc" }> = {
  idle: { label: "Aguardando", color: "zinc" },
  uploading: { label: "Enviando", color: "sky" },
  processing: { label: "Processando", color: "yellow" },
  done: { label: "Concluído", color: "green" },
  error: { label: "Erro", color: "red" },
};

export default function HomePage() {
  const { phase, jobId, glbUrl, errorMessage, reset } = useAppStore();
  const { upload } = useUpload();

  // Abre WebSocket de progresso quando o job estiver ativo
  useJobProgress(phase === "processing" ? jobId : null);

  const handleFile = async (file: File) => {
    try {
      await upload(file);
    } catch (err) {
      useAppStore.getState().setPhase("error");
      useAppStore.getState().pushLogEntry({
        timestamp: new Date().toISOString(),
        step: "upload",
        message: `[UPLOAD] ERRO: ${err}`,
        error: true,
      });
    }
  };

  const badge = PHASE_BADGE[phase] ?? PHASE_BADGE.idle;

  return (
    <main className="mx-auto max-w-4xl px-4 py-10 space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-zinc-100">Reconstrução 3D</h1>
          <p className="text-sm text-zinc-500 mt-1">
            Upload de vídeo → pipeline de reconstrução → modelo navegável
          </p>
        </div>
        <div className="flex items-center gap-3">
          <Badge color={badge.color}>{badge.label}</Badge>
          {phase !== "idle" && (
            <Button variant="ghost" onClick={reset} className="text-xs">
              Novo upload
            </Button>
          )}
        </div>
      </div>

      {/* Upload (fase idle) */}
      {phase === "idle" && (
        <UploadZone onFileSelected={handleFile} />
      )}

      {/* Pipeline progress + log (fases uploading / processing / error) */}
      {(phase === "uploading" || phase === "processing" || phase === "error") && (
        <div className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-6 space-y-5">
          <h2 className="text-base font-semibold text-zinc-200">Pipeline de reconstrução</h2>
          <PipelineStatus />
          {phase === "error" && errorMessage && (
            <div className="rounded-lg bg-red-950/40 border border-red-800 p-3 text-sm text-red-300">
              {errorMessage}
            </div>
          )}
        </div>
      )}

      {/* Viewer 3D (fase done) */}
      {phase === "done" && glbUrl && (
        <div className="space-y-5">
          <div className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-6 space-y-4">
            <h2 className="text-base font-semibold text-zinc-200">Logs do pipeline</h2>
            <PipelineStatus />
          </div>
          <div className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-6 space-y-4">
            <h2 className="text-base font-semibold text-zinc-200">Modelo 3D</h2>
            <ModelViewer glbUrl={glbUrl} />
          </div>
        </div>
      )}
    </main>
  );
}
