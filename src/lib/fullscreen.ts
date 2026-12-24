import { useCallback, useEffect, useRef, useState } from "react";

/**
 * Pełny ekran dla jednej ramki. Gdy przeglądarka go nie obsługuje (iPhone),
 * ramka z klasą `is-fullscreen` wypełnia całe okno strony.
 */
export function useFullscreen() {
  const ref = useRef<HTMLDivElement>(null);
  const [open, setOpen] = useState(false);

  /** Obietnica kończy się, gdy strona wróciła na ekran i można ją przewijać. */
  const close = useCallback(async () => {
    setOpen(false);
    if (ref.current && document.fullscreenElement === ref.current) await document.exitFullscreen().catch(() => {});
  }, []);

  const toggle = useCallback(() => {
    if (open) {
      void close();
      return;
    }
    setOpen(true);
    // odmowa nic nie psuje, zostaje widok na całe okno
    ref.current?.requestFullscreen?.().catch(() => {});
  }, [close, open]);

  useEffect(() => {
    if (!open) return;
    const onChange = () => {
      if (!document.fullscreenElement) setOpen(false);
    };
    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") void close();
    };
    const { overflow } = document.body.style;
    document.body.style.overflow = "hidden";
    document.addEventListener("fullscreenchange", onChange);
    document.addEventListener("keydown", onKey);
    return () => {
      document.body.style.overflow = overflow;
      document.removeEventListener("fullscreenchange", onChange);
      document.removeEventListener("keydown", onKey);
    };
  }, [close, open]);

  return { ref, open, toggle, close };
}
