"use client";

import { useThree } from "@react-three/fiber";
import { useCallback } from "react";
import * as THREE from "three";

const DEFAULT_POSITION = new THREE.Vector3(0, 1.5, 4);
const DEFAULT_TARGET = new THREE.Vector3(0, 0, 0);

// Componente R3F interno (dentro do Canvas) que expõe um callback para resetar
export function CameraResetTrigger({ onReady }: { onReady: (fn: () => void) => void }) {
  const { camera, controls } = useThree();

  const reset = useCallback(() => {
    camera.position.copy(DEFAULT_POSITION);
    if (controls && "target" in controls) {
      const c = controls as unknown as { target: THREE.Vector3; update: () => void };
      c.target.copy(DEFAULT_TARGET);
      c.update();
    }
  }, [camera, controls]);

  // Expõe a função para o componente pai (fora do Canvas)
  onReady(reset);
  return null;
}
