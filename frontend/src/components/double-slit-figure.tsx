"use client";

import { useId, useState } from "react";

const WAVELENGTH_UM = 0.532;
const VIEW_MM = 30;
const STEPS = 240;

export function DoubleSlitFigure() {
  const id = useId();
  const [gap, setGap] = useState(10);

  const distance = gap / 100; // mm
  const spacing = WAVELENGTH_UM / distance; // mm, with the wall 1 m away
  const stops: string[] = [];
  const points: string[] = [];
  for (let i = 0; i <= STEPS; i++) {
    const y = (i / STEPS - 0.5) * VIEW_MM;
    const v = Math.cos((Math.PI * y) / spacing) ** 2;
    const rgb = [10 + 100 * v, 20 + 225 * v, 60 + 70 * v].map(Math.round).join(",");
    stops.push(`rgb(${rgb}) ${((i / STEPS) * 100).toFixed(2)}%`);
    points.push(`${((i / STEPS) * 600).toFixed(1)},${(84 - 78 * v).toFixed(1)}`);
  }

  return (
    <figure className="figure">
      <div
        role="img"
        aria-label={`Bright and dark stripes, ${spacing.toFixed(1)} millimetres apart`}
        className="figure-wall"
        style={{ background: `linear-gradient(to right, ${stops.join(",")})` }}
      />
      <svg aria-hidden="true" viewBox="0 0 600 90" preserveAspectRatio="none">
        <polyline
          points={points.join(" ")}
          fill="none"
          stroke="#ffb3a1"
          strokeWidth="2.5"
          vectorEffect="non-scaling-stroke"
        />
      </svg>
      <label htmlFor={id}>
        <span>Slit distance: {distance.toFixed(2)} mm</span>
        <span>Stripe spacing: {spacing.toFixed(1)} mm</span>
      </label>
      <input
        id={id}
        type="range"
        min={5}
        max={30}
        value={gap}
        onChange={(event) => setGap(Number(event.target.value))}
      />
      <figcaption>Green laser (532 nm), wall 1 m away. The view is 30 mm wide.</figcaption>
    </figure>
  );
}
