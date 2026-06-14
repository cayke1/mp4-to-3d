"use client";

import { useAppStore } from "@/store/appStore";
import { UploadProgress } from "@/components/upload/UploadProgress";
import { StepIndicator } from "@/components/pipeline/StepIndicator";
import { LogStream } from "@/components/pipeline/LogStream";
import type { PipelineStep } from "@/types";

export function PipelineStatus() {
  const { phase, uploadProgress, pipelineProgress, currentStep, logEntries } =
    useAppStore();

  return (
    <div className="flex flex-col gap-4 w-full">
      {phase === "uploading" && (
        <UploadProgress percent={uploadProgress} label="Enviando vídeo..." />
      )}

      {(phase === "processing" || phase === "done" || phase === "error") && (
        <>
          <div className="flex items-center justify-between">
            <span className="text-sm text-zinc-400">Progresso do pipeline</span>
            <span className="text-sm font-medium text-zinc-200">
              {pipelineProgress.toFixed(0)}%
            </span>
          </div>
          <UploadProgress percent={pipelineProgress} label="" />
          <StepIndicator
            currentStep={currentStep as PipelineStep | null}
            phase={phase}
          />
        </>
      )}

      <LogStream entries={logEntries} />
    </div>
  );
}
