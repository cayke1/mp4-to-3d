import { create } from "zustand";
import type { AppPhase, LogEntry, ProgressEvent } from "@/types";

interface AppState {
  phase: AppPhase;
  videoId: string | null;
  jobId: string | null;
  uploadProgress: number;
  pipelineProgress: number;
  currentStep: string | null;
  logEntries: LogEntry[];
  glbUrl: string | null;
  errorMessage: string | null;

  setPhase: (phase: AppPhase) => void;
  setVideoId: (id: string) => void;
  setJobId: (id: string) => void;
  setUploadProgress: (p: number) => void;
  pushLogEntry: (entry: LogEntry) => void;
  handleProgressEvent: (event: ProgressEvent) => void;
  reset: () => void;
}

const initialState = {
  phase: "idle" as AppPhase,
  videoId: null,
  jobId: null,
  uploadProgress: 0,
  pipelineProgress: 0,
  currentStep: null,
  logEntries: [] as LogEntry[],
  glbUrl: null,
  errorMessage: null,
};

export const useAppStore = create<AppState>((set) => ({
  ...initialState,

  setPhase: (phase) => set({ phase }),
  setVideoId: (videoId) => set({ videoId }),
  setJobId: (jobId) => set({ jobId }),
  setUploadProgress: (uploadProgress) => set({ uploadProgress }),

  pushLogEntry: (entry) =>
    set((s) => ({
      logEntries: [...s.logEntries.slice(-499), entry],
    })),

  handleProgressEvent: (event) =>
    set((s) => ({
      pipelineProgress: event.progress,
      currentStep: event.step,
      logEntries: [
        ...s.logEntries.slice(-499),
        {
          timestamp: event.timestamp,
          step: event.step,
          message: event.message,
          error: event.error,
        },
      ],
      phase: event.done ? "done" : event.error ? "error" : "processing",
      glbUrl: event.artifact_url ?? s.glbUrl,
      errorMessage: event.error ? event.message : s.errorMessage,
    })),

  reset: () => set(initialState),
}));
