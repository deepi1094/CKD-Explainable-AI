import type { Marker, Person } from "./report";

/** Geometry and motion of the filter. No drawing here, so it can be tested on its own. */

export interface Dot {
  risk: number;
  marker: Marker;
  radius: number;
  x: number;
  y: number;
  targetX: number;
  targetY: number;
  /** Pore to pass through first, while the dot is changing sides. */
  gate: number | null;
  /** Personal pace, so a crowd does not move as one block. */
  pace: number;
  held: boolean;
}

export interface Layout {
  width: number;
  height: number;
  membrane: number;
  pitch: number;
  band: number;
}

const GROUP_GAP = 1.6; // in pitches, between people with and without a marker
export const FOOT = 30;

export function makeLayout(width: number, height: number, people: number): Layout {
  const band = 80; // room for the group labels
  const side = height / 2 - band - 16;
  // Sized so that everyone fits on one side: the cut-off can then move without rescaling.
  let pitch = Math.sqrt((width * side) / people);
  while (Math.ceil(people / Math.max(1, Math.floor(side / pitch))) * pitch + pitch * 3 > width) {
    pitch *= 0.985;
  }
  return { width, height, membrane: height / 2, pitch, band };
}

export function makeDots(people: readonly Person[], layout: Layout): Dot[] {
  const top = Math.max(...people.map(([risk]) => risk));
  return people.map(([risk, marker], i) => ({
    risk,
    marker,
    radius: layout.pitch * (0.15 + 0.3 * Math.sqrt(risk / top)),
    x: ((i * 0.618034) % 1) * layout.width,
    y: layout.band + ((i * 0.754878) % 1) * (layout.membrane - layout.band - 16),
    targetX: 0,
    targetY: 0,
    gate: null,
    pace: 0.7 + ((i * 0.569841) % 1) * 0.6,
    held: true,
  }));
}

export interface GroupOffsets {
  held: number;
  passed: number;
}

/** Give every dot its seat for a cut-off. Returns where each side's second group starts. */
export function seat(dots: Dot[], layout: Layout, threshold: number): GroupOffsets {
  const { membrane, pitch, height, band } = layout;
  const rows = Math.max(1, Math.floor((height / 2 - band - 16) / pitch));
  const place = (group: Dot[], fromX: number, held: boolean): number => {
    group.sort((a, b) => b.risk - a.risk);
    group.forEach((dot, i) => {
      const column = Math.floor(i / rows);
      const row = i % rows;
      dot.targetX = fromX + (column + 0.5) * pitch;
      const away = 16 + (row + 0.5) * pitch;
      dot.targetY = held ? membrane - away : membrane + away;
      if (dot.held !== held) {
        dot.held = held;
        dot.gate = (Math.floor(dot.x / FOOT) + 1) * FOOT;
        if (dot.gate > layout.width) dot.gate -= FOOT;
      }
    });
    return group.length ? fromX + Math.ceil(group.length / rows) * pitch + GROUP_GAP * pitch : 0;
  };
  const side = (held: boolean): number => {
    const here = dots.filter((d) => d.risk >= threshold === held);
    const next = place(here.filter((d) => d.marker > 0), 0, held);
    place(here.filter((d) => d.marker === 0), next, held);
    return next;
  };
  return { held: side(true), passed: side(false) };
}

/** Move everyone forward by dt seconds. Returns false once all are seated. */
export function step(dots: Dot[], layout: Layout, dt: number): boolean {
  let moving = false;
  for (const dot of dots) {
    const throughGate = dot.gate !== null;
    const tx = dot.gate ?? dot.targetX;
    const ty = throughGate ? layout.membrane : dot.targetY;
    const ease = 1 - Math.exp(-dt * (throughGate ? 9 : 5) * dot.pace);
    dot.x += (tx - dot.x) * ease;
    dot.y += (ty - dot.y) * ease;
    if (throughGate) {
      if (Math.abs(ty - dot.y) < 6 && Math.abs(tx - dot.x) < 6) dot.gate = null;
      moving = true;
    } else if (Math.abs(tx - dot.x) > 0.15 || Math.abs(ty - dot.y) > 0.15) {
      moving = true;
    } else {
      dot.x = tx;
      dot.y = ty;
    }
  }
  return moving;
}

export function settle(dots: Dot[]): void {
  for (const dot of dots) {
    dot.x = dot.targetX;
    dot.y = dot.targetY;
    dot.gate = null;
  }
}

export function nearest(dots: readonly Dot[], x: number, y: number, reach: number): Dot | null {
  let best: Dot | null = null;
  let distance = reach * reach;
  for (const dot of dots) {
    const d = (dot.x - x) ** 2 + (dot.y - y) ** 2;
    if (d < distance) {
      best = dot;
      distance = d;
    }
  }
  return best;
}
