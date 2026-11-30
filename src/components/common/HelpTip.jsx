import React, { useState, useRef, useEffect } from "react";
import { HelpCircle } from "lucide-react";

/**
 * HelpTip — icon ? nhỏ, hover/click hiện tooltip chứa text giải thích/hướng dẫn.
 */
export function HelpTip({ text, size = 14, className = "", asSpan = false, id }) {
  const [open, setOpen] = useState(false);
  const ref = useRef(null);

  useEffect(() => {
    if (!open) return;
    const handler = (e) => {
      if (ref.current && !ref.current.contains(e.target)) setOpen(false);
    };
    document.addEventListener("pointerdown", handler);
    return () => document.removeEventListener("pointerdown", handler);
  }, [open]);

  if (!text) return null;

  const Trigger = asSpan ? "span" : "button";
  const triggerProps = asSpan
    ? { role: "button", tabIndex: 0 }
    : { type: "button" };

  return (
    <span
      ref={ref}
      className={`group/tip relative inline-flex items-center align-middle ${className}`}
      onMouseEnter={() => setOpen(true)}
      onMouseLeave={() => setOpen(false)}
    >
      <Trigger
        {...triggerProps}
        onClick={(e) => {
          e.stopPropagation();
          setOpen((v) => !v);
        }}
        onKeyDown={
          asSpan
            ? (e) => {
                if (e.key === "Enter" || e.key === " ") {
                  e.preventDefault();
                  e.stopPropagation();
                  setOpen((v) => !v);
                }
              }
            : undefined
        }
        aria-expanded={open}
        aria-label="Xem giải thích"
        className="inline-flex items-center justify-center text-slate-400 hover:text-indigo-600 focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 rounded-full cursor-help transition shrink-0"
      >
        <HelpCircle size={size} />
      </Trigger>
      <span
        id={id}
        role="tooltip"
        className={`${
          open ? "block" : "hidden group-hover/tip:block group-focus-within/tip:block"
        } absolute z-50 bottom-full left-1/2 -translate-x-1/2 mb-2 w-max max-w-[260px] sm:max-w-sm px-3 py-2 rounded-lg bg-slate-800 text-white text-[11px] font-normal normal-case tracking-normal leading-relaxed shadow-lg pointer-events-none whitespace-normal text-left [overflow-wrap:anywhere]`}
      >
        {text}
        <span className="absolute top-full left-1/2 -translate-x-1/2 border-4 border-transparent border-t-slate-800" />
      </span>
    </span>
  );
}
