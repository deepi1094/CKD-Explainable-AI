import { useCallback, useEffect, useLayoutEffect, useRef, useState } from "react";

export const VIEWS = ["filter", "person", "drivers", "evidence", "method"] as const;
export type View = (typeof VIEWS)[number];

function readView(): View {
  const name = window.location.hash.slice(1);
  return (VIEWS as readonly string[]).includes(name) ? (name as View) : "filter";
}

/** Current view, kept in the URL hash so that links and the back button work. */
export function useView(): [View, (view: View) => void] {
  const [view, setView] = useState<View>(readView);
  useEffect(() => {
    const sync = () => setView(readView());
    window.addEventListener("hashchange", sync);
    return () => window.removeEventListener("hashchange", sync);
  }, []);
  const go = useCallback((next: View) => {
    setView(next);
    // Inside an embedding frame the address may be locked. The view still changes.
    try {
      window.location.hash = next;
    } catch {
      /* the state above is enough */
    }
  }, []);
  return [view, go];
}

/** A finger lifting is not a finger leaving: a tapped value stays until the next tap. */
export const mouseOnly = (clear: () => void) => (event: React.PointerEvent) => {
  if (event.pointerType === "mouse") clear();
};

/** Where a key moves a pointer on a scale from 0 to last. null for other keys. */
export function keyStep(key: string, from: number, last: number): number | null {
  const jump = { ArrowLeft: -1, ArrowDown: -1, ArrowRight: 1, ArrowUp: 1, PageUp: 10, PageDown: -10 }[key];
  if (key === "Home") return 0;
  if (key === "End") return last;
  return jump === undefined ? null : Math.min(last, Math.max(0, from + jump));
}

export function useWidth<T extends HTMLElement>(): [React.RefObject<T | null>, number] {
  const ref = useRef<T>(null);
  const [width, setWidth] = useState(0);
  useLayoutEffect(() => {
    const element = ref.current;
    if (!element) return;
    setWidth(element.clientWidth);
    const observer = new ResizeObserver(([entry]) => {
      if (entry) setWidth(Math.round(entry.contentRect.width));
    });
    observer.observe(element);
    return () => observer.disconnect();
  }, []);
  return [ref, width];
}

export function useReducedMotion(): boolean {
  const query = "(prefers-reduced-motion: reduce)";
  const [reduced, setReduced] = useState(() => window.matchMedia(query).matches);
  useEffect(() => {
    const media = window.matchMedia(query);
    const sync = () => setReduced(media.matches);
    media.addEventListener("change", sync);
    return () => media.removeEventListener("change", sync);
  }, []);
  return reduced;
}
