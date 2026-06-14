"use client";

import { OrbitControls } from "@react-three/drei";

export function Controls() {
  return (
    <OrbitControls
      enableDamping
      dampingFactor={0.05}
      enableZoom
      enablePan
      minDistance={0.5}
      maxDistance={50}
    />
  );
}
