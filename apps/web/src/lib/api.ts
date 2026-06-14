import axios from "axios";
import { useQuery } from "@tanstack/react-query";
import { API_BASE_URL } from "@/lib/constants";
import type { VideoResponse, JobResponse, ModelResponse } from "@/types";

const http = axios.create({ baseURL: API_BASE_URL });

export const api = {
  initiateUpload: (payload: {
    filename: string;
    size_bytes: number;
    total_chunks: number;
  }) =>
    http
      .post<VideoResponse>("/videos/upload", payload)
      .then((r) => r.data),

  uploadChunk: (videoId: string, chunkIndex: number, blob: Blob, filename: string) => {
    const fd = new FormData();
    fd.append("chunk_index", String(chunkIndex));
    fd.append("chunk", blob, filename);
    return http.post(`/videos/${videoId}/chunk`, fd).then((r) => r.data);
  },

  finalizeUpload: (videoId: string) =>
    http
      .post<JobResponse>(`/videos/${videoId}/finalize`)
      .then((r) => r.data),

  startJob: (jobId: string) =>
    http.post<JobResponse>(`/jobs/${jobId}/start`).then((r) => r.data),

  getJob: (jobId: string) =>
    http.get<JobResponse>(`/jobs/${jobId}`).then((r) => r.data),

  getResult: (jobId: string) =>
    http.get<ModelResponse>(`/jobs/${jobId}/result`).then((r) => r.data),
};

export function useJob(jobId: string | null) {
  return useQuery({
    queryKey: ["job", jobId],
    queryFn: () => api.getJob(jobId!),
    enabled: !!jobId,
    refetchInterval: (query) => {
      const status = query.state.data?.status;
      return status === "done" || status === "failed" ? false : 3000;
    },
  });
}
