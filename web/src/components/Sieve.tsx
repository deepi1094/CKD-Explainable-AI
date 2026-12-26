import { useEffect, useMemo, useRef, useState } from "react";
import { count, percent } from "../lib/format";
import { mouseOnly, useReducedMotion, useWidth } from "../lib/hooks";
import type { Confusion, Person } from "../lib/report";
import { FOOT, makeDots, makeLayout, nearest, seat, settle, step, type Dot, type GroupOffsets, type Layout } from "../lib/sieve";

const RUSSET = "#793327";
const PINK = "#f37f94";
const LEMON = "#ffefae";
const OLIVE = "#42533e";
const MARKERS = [
  "No kidney marker found.",
  "Raised albumin in the urine.",
  "Low filtration rate.",
  "Raised albumin and low filtration rate.",
];
const LABEL_WIDTH = 118;

function draw(ctx: CanvasRenderingContext2D, dots: Dot[], layout: Layout, cut: number, ratio: number) {
  const { width, height, membrane } = layout;
  ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
  ctx.clearRect(0, 0, width, height);

  // The membrane: a row of foot processes. The gap between them is the cut-off.
  const gap = 3 + Math.sqrt(cut) * 21;
  ctx.fillStyle = PINK;
  ctx.beginPath();
  for (let x = -FOOT; x <= width + FOOT; x += FOOT) {
    // Browsers from before 2023 have no roundRect.
    if (ctx.roundRect) ctx.roundRect(x + gap / 2, membrane - 6, FOOT - gap, 12, 6);
    else ctx.rect(x + gap / 2, membrane - 6, FOOT - gap, 12);
  }
  ctx.fill();

  ctx.lineWidth = 1.4;
  for (const dot of dots) {
    const above = dot.y < membrane;
    ctx.beginPath();
    ctx.arc(dot.x, dot.y, dot.radius, 0, Math.PI * 2);
    if (dot.marker > 0) {
      ctx.fillStyle = PINK;
      ctx.fill();
      if (!above) {
        ctx.strokeStyle = RUSSET;
        ctx.stroke();
      }
    } else {
      ctx.strokeStyle = above ? LEMON : OLIVE;
      ctx.stroke();
    }
  }
}

interface Props {
  people: readonly Person[];
  cut: number;
  result: Confusion;
}

export function Sieve({ people, cut, result }: Props) {
  const [box, width] = useWidth<HTMLDivElement>();
  const canvas = useRef<HTMLCanvasElement>(null);
  const dots = useRef<Dot[]>([]);
  const frame = useRef(0);
  // The crowd filters through once, on arrival. A resized window just redraws it.
  const arrived = useRef(false);
  const drawnLayout = useRef<Layout | null>(null);
  const reduced = useReducedMotion();
  const [offsets, setOffsets] = useState<GroupOffsets>({ held: 0, passed: 0 });
  const [hovered, setHovered] = useState<Dot | null>(null);
  const height = width < 640 ? 540 : 580;
  const layout = useMemo(
    () => (width > 0 ? makeLayout(width, height, people.length) : null),
    [width, height, people.length],
  );

  useEffect(() => {
    if (!layout) return;
    dots.current = makeDots(people, layout);
  }, [layout, people]);

  useEffect(() => {
    const element = canvas.current;
    const ctx = element?.getContext("2d");
    if (!element || !ctx || !layout) return;
    const ratio = Math.min(window.devicePixelRatio || 1, 2);
    const wide = Math.round(layout.width * ratio);
    const tall = Math.round(layout.height * ratio);
    if (element.width !== wide || element.height !== tall) {
      element.width = wide;
      element.height = tall;
    }
    setOffsets(seat(dots.current, layout, cut));
    setHovered(null);
    const resized = arrived.current && drawnLayout.current !== layout;
    arrived.current = true;
    drawnLayout.current = layout;
    if (reduced || resized) {
      settle(dots.current);
      draw(ctx, dots.current, layout, cut, ratio);
      return;
    }
    let last = performance.now();
    const tick = (now: number) => {
      const dt = Math.min(0.05, Math.max(0, (now - last) / 1000));
      last = now;
      const moving = step(dots.current, layout, dt);
      draw(ctx, dots.current, layout, cut, ratio);
      if (moving) frame.current = requestAnimationFrame(tick);
    };
    draw(ctx, dots.current, layout, cut, ratio);
    frame.current = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame.current);
  }, [layout, cut, reduced]);

  const find = (event: React.PointerEvent<HTMLCanvasElement>) => {
    const area = event.currentTarget.getBoundingClientRect();
    setHovered(nearest(dots.current, event.clientX - area.left, event.clientY - area.top, 14));
  };

  const secondLabel = (offset: number, first: number) =>
    first === 0 ? 0 : Math.min(Math.max(offset, LABEL_WIDTH), Math.max(0, width - LABEL_WIDTH));

  const labels = [
    { side: "above", x: 0, n: result.tp, text: "with a marker, found" },
    { side: "above", x: secondLabel(offsets.held, result.tp), n: result.fp, text: "without one, held too" },
    { side: "below", x: 0, n: result.fn, text: "with a marker, missed" },
    { side: "below", x: secondLabel(offsets.passed, result.fn), n: result.tn, text: "without one, let through" },
  ];

  return (
    <div className="sieve">
      <div className="sieve-box" ref={box} style={{ height }}>
        <canvas
          ref={canvas}
          style={{ height }}
          role="img"
          aria-label={`A filter. Held above it: ${result.tp} people with a kidney marker and ${result.fp} without. Passed below it: ${result.fn} with a marker and ${result.tn} without.`}
          onPointerMove={find}
          onPointerDown={find}
          onPointerLeave={mouseOnly(() => setHovered(null))}
        />
        {labels.map(
          (label) =>
            label.n > 0 && (
              <p
                key={label.text}
                className={`group-label ${label.side}`}
                style={{ transform: `translateX(${label.x}px)`, width: LABEL_WIDTH }}
                aria-hidden="true"
              >
                <b>{count(label.n)}</b>
                {label.text}
              </p>
            ),
        )}
        {hovered && (
          <p
            className="dot-note"
            style={{
              left: Math.max(0, Math.min(hovered.x + 14, width - 215)),
              top: hovered.y > height - 110 ? hovered.y - 78 : hovered.y + 14,
            }}
          >
            <b>Risk {percent(hovered.risk, 1)}</b>
            {MARKERS[hovered.marker]}
          </p>
        )}
      </div>
    </div>
  );
}
