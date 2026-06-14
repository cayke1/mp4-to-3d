import { ButtonHTMLAttributes } from "react";
import { clsx } from "clsx";

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "secondary" | "ghost";
}

export function Button({ variant = "primary", className, children, ...props }: ButtonProps) {
  return (
    <button
      className={clsx(
        "inline-flex items-center justify-center rounded-lg px-4 py-2 text-sm font-medium transition-colors focus:outline-none focus:ring-2 focus:ring-sky-500 disabled:opacity-50 disabled:cursor-not-allowed",
        {
          "bg-sky-500 text-white hover:bg-sky-600": variant === "primary",
          "bg-zinc-700 text-zinc-100 hover:bg-zinc-600": variant === "secondary",
          "bg-transparent text-zinc-400 hover:text-zinc-100": variant === "ghost",
        },
        className,
      )}
      {...props}
    >
      {children}
    </button>
  );
}
