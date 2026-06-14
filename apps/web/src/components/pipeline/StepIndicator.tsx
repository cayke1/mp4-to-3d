"use client";

import { clsx } from "clsx";
import { PIPELINE_STEPS, type PipelineStep } from "@/types";

interface StepIndicatorProps {
  currentStep: PipelineStep | null;
  phase: string;
}

const stepOrder = PIPELINE_STEPS.map((s) => s.key);

function stepIndex(step: PipelineStep | null): number {
  if (!step) return -1;
  return stepOrder.indexOf(step);
}

export function StepIndicator({ currentStep, phase }: StepIndicatorProps) {
  const current = stepIndex(currentStep);

  return (
    <div className="flex flex-wrap gap-2">
      {PIPELINE_STEPS.map((step, idx) => {
        const done = idx < current || phase === "done";
        const active = idx === current && phase !== "done";
        const failed = phase === "error" && idx === current;

        return (
          <div
            key={step.key}
            className={clsx(
              "flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-medium transition-colors",
              {
                "bg-green-900/50 text-green-300": done,
                "bg-sky-900/50 text-sky-300 ring-1 ring-sky-500": active,
                "bg-red-900/50 text-red-300": failed,
                "bg-zinc-800 text-zinc-500": !done && !active && !failed,
              },
            )}
          >
            {done && <span>✓</span>}
            {active && <Spinner />}
            {failed && <span>✗</span>}
            {step.label}
          </div>
        );
      })}
    </div>
  );
}

function Spinner() {
  return (
    <svg
      className="h-3 w-3 animate-spin"
      xmlns="http://www.w3.org/2000/svg"
      fill="none"
      viewBox="0 0 24 24"
    >
      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
      <path
        className="opacity-75"
        fill="currentColor"
        d="M4 12a8 8 0 018-8v8H4z"
      />
    </svg>
  );
}
