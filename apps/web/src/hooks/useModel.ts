"use client";

import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";

export function useModel(jobId: string | null) {
  return useQuery({
    queryKey: ["model", jobId],
    queryFn: () => api.getResult(jobId!),
    enabled: !!jobId,
    staleTime: Infinity,
  });
}
