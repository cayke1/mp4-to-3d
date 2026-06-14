"use client";

import { useGLTF } from "@react-three/drei";
import { Suspense } from "react";
import { Html } from "@react-three/drei";

interface SceneProps {
  glbUrl: string;
}

function Model({ glbUrl }: SceneProps) {
  const { scene } = useGLTF(glbUrl);
  return <primitive object={scene} />;
}

export function Scene({ glbUrl }: SceneProps) {
  return (
    <Suspense
      fallback={
        <Html center>
          <div className="text-white text-sm bg-black/50 px-4 py-2 rounded-lg">
            Carregando modelo...
          </div>
        </Html>
      }
    >
      <Model glbUrl={glbUrl} />
    </Suspense>
  );
}
