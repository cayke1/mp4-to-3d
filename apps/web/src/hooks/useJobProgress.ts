"use client";

import { useEffect, useRef } from "react";
import { useAppStore } from "@/store/appStore";
import { WS_BASE_URL } from "@/lib/constants";
import type { ProgressEvent } from "@/types";

export function useJobProgress(jobId: string | null) {
  const handleProgressEvent = useAppStore((s) => s.handleProgressEvent);
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    if (!jobId) return;

    let retries = 0;
    const maxRetries = 5;

    function connect() {
      const ws = new WebSocket(`${WS_BASE_URL}/jobs/${jobId}/progress`);
      wsRef.current = ws;

      ws.onmessage = (e: MessageEvent) => {
        try {
          const event = JSON.parse(e.data) as ProgressEvent;
          handleProgressEvent(event);
          if (event.done || event.error) {
            ws.close();
          }
        } catch {
          // JSON malformado — ignora
        }
      };

      ws.onerror = () => {
        if (retries < maxRetries) {
          retries++;
          setTimeout(connect, Math.min(1000 * 2 ** retries, 10000));
        }
      };

      ws.onclose = () => {
        wsRef.current = null;
      };
    }

    connect();
    return () => wsRef.current?.close();
  }, [jobId, handleProgressEvent]);
}
