export type PipelineStep =
  | "extracting_frames"
  | "extracting_features"
  | "sparse_reconstruction"
  | "dense_reconstruction"
  | "exporting"
  | "done"
  | "failed";

export interface ProgressEvent {
  job_id: string;
  step: PipelineStep;
  progress: number;
  message: string;
  timestamp: string;
  error?: boolean;
  done?: boolean;
  artifact_url?: string;
}

export interface LogEntry {
  timestamp: string;
  step: string;
  message: string;
  error?: boolean;
}

export type AppPhase = "idle" | "uploading" | "processing" | "done" | "error";

export interface VideoResponse {
  id: string;
  filename: string;
  original_filename: string;
  size_bytes: number;
  status: string;
  upload_date: string;
  total_chunks: number | null;
  received_chunks: number;
}

export interface JobResponse {
  id: string;
  video_id: string;
  status: string;
  progress: number;
  created_at: string;
  updated_at: string;
  error_message: string | null;
  celery_task_id: string | null;
}

export interface ModelResponse {
  id: string;
  job_id: string;
  glb_url: string;
  preview_image_url: string | null;
  created_at: string;
  metadata_json: string | null;
}

export const PIPELINE_STEPS: { key: PipelineStep; label: string }[] = [
  { key: "extracting_frames", label: "Extraindo Frames" },
  { key: "extracting_features", label: "Detectando Features" },
  { key: "sparse_reconstruction", label: "Reconstrução Esparsa" },
  { key: "dense_reconstruction", label: "Reconstrução Densa / NeRF" },
  { key: "exporting", label: "Exportando GLB" },
  { key: "done", label: "Concluído" },
];
