"use client";

import { useRef, useCallback } from "react";
import { Canvas } from "@react-three/fiber";
import { Environment } from "@react-three/drei";
import { Scene } from "@/components/viewer/Scene";
import { Controls } from "@/components/viewer/Controls";
import { CameraResetTrigger } from "@/components/viewer/CameraReset";
import { Button } from "@/components/ui/Button";

interface ModelViewerProps {
  glbUrl: string;
}

export function ModelViewer({ glbUrl }: ModelViewerProps) {
  const resetRef = useRef<(() => void) | null>(null);

  const handleReady = useCallback((fn: () => void) => {
    resetRef.current = fn;
  }, []);

  return (
    <div className="relative w-full h-[560px] rounded-2xl overflow-hidden bg-zinc-900 border border-zinc-800">
      {/* Controles overlay */}
      <div className="absolute top-3 right-3 z-10 flex gap-2">
        <Button
          variant="secondary"
          onClick={() => resetRef.current?.()}
          className="text-xs px-3 py-1"
        >
          Resetar câmera
        </Button>
      </div>

      <div className="absolute bottom-3 left-3 z-10 text-xs text-zinc-500">
        Arraste para orbitar · Scroll para zoom · Shift+arraste para mover
      </div>

      <Canvas
        camera={{ fov: 60, position: [0, 1.5, 4], near: 0.01, far: 1000 }}
        gl={{ antialias: true }}
      >
        <ambientLight intensity={0.5} />
        <directionalLight position={[5, 10, 5]} intensity={1} castShadow />
        <Environment preset="apartment" />
        <Scene glbUrl={glbUrl} />
        <Controls />
        <CameraResetTrigger onReady={handleReady} />
      </Canvas>
    </div>
  );
}
