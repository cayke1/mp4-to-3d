"use client";

import { useCallback } from "react";
import { useAppStore } from "@/store/appStore";
import { api } from "@/lib/api";
import { CHUNK_SIZE } from "@/lib/constants";
import type { JobResponse } from "@/types";

const MAX_RETRIES = 3;

export function useUpload() {
  const { setPhase, setVideoId, setJobId, setUploadProgress } = useAppStore();

  const upload = useCallback(async (file: File): Promise<JobResponse> => {
    setPhase("uploading");
    setUploadProgress(0);

    const totalChunks = Math.ceil(file.size / CHUNK_SIZE);

    // 1. Inicia upload
    const video = await api.initiateUpload({
      filename: file.name,
      size_bytes: file.size,
      total_chunks: totalChunks,
    });
    setVideoId(video.id);

    // 2. Envia chunks com retry por chunk
    for (let i = 0; i < totalChunks; i++) {
      const blob = file.slice(i * CHUNK_SIZE, (i + 1) * CHUNK_SIZE);
      await uploadChunkWithRetry(video.id, i, blob, file.name);
      setUploadProgress(((i + 1) / totalChunks) * 100);
    }

    // 3. Finaliza
    const job = await api.finalizeUpload(video.id);
    setJobId(job.id);
    setUploadProgress(100);

    // 4. Inicia pipeline
    await api.startJob(job.id);
    setPhase("processing");

    return job;
  }, [setPhase, setVideoId, setJobId, setUploadProgress]);

  return { upload };
}

async function uploadChunkWithRetry(
  videoId: string,
  index: number,
  blob: Blob,
  filename: string,
  attempt = 0,
): Promise<void> {
  try {
    await api.uploadChunk(videoId, index, blob, filename);
  } catch (err) {
    if (attempt < MAX_RETRIES) {
      await new Promise((r) => setTimeout(r, 500 * 2 ** attempt));
      return uploadChunkWithRetry(videoId, index, blob, filename, attempt + 1);
    }
    throw new Error(`Chunk ${index} falhou após ${MAX_RETRIES} tentativas: ${err}`);
  }
}
