import { clsx } from "clsx";

interface BadgeProps {
  children: React.ReactNode;
  color?: "sky" | "green" | "red" | "yellow" | "zinc";
}

export function Badge({ children, color = "zinc" }: BadgeProps) {
  return (
    <span
      className={clsx(
        "inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium",
        {
          "bg-sky-900/50 text-sky-300": color === "sky",
          "bg-green-900/50 text-green-300": color === "green",
          "bg-red-900/50 text-red-300": color === "red",
          "bg-yellow-900/50 text-yellow-300": color === "yellow",
          "bg-zinc-800 text-zinc-400": color === "zinc",
        },
      )}
    >
      {children}
    </span>
  );
}
