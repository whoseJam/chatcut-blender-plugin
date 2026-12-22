---
name: motion-design
description: "动态图形的节奏、缓动与循环"
---

## 3. Composition rules that hold up

- One focal point per beat. If two things are equally bright, equally large, and equally moving, there is no hierarchy.
- Contrast is relative: if everything glows, nothing does.
- Negative space is a feature. A 30% empty frame reads as confidence.
- Align to something — a grid, an optical centre, or a deliberate diagonal. Near-alignment looks like a mistake.
- Keep the subject out of the outer 5% on social formats.
- For text over imagery, ensure a luminance difference of at least ~4.5:1 for body copy; add a scrim rather than a heavy shadow.
- Depth cues in 2D: scale, blur, opacity, overlap, parallax. Use one or two, not all four.

## 4. Timing

Duration communicates weight. Rough starting points at 30 FPS:

| Element | Entrance | Exit | Dwell |
|---|---|---|---|
| Short headline (1–3 words) | 12–18 f | 8–12 f | ≥ 24 f |
| Long headline | 18–24 f | 12 f | ≥ 45 f |
| Body line | 12–16 f | 8 f | ≥ 30 f |
| Logo reveal | 24–40 f | 12 f | ≥ 45 f |
| Chart | 30–45 f | 10 f | ≥ 60 f |
| Full-screen transition | 10–18 f | — | — |
| Camera move (3D) | 45–90 f | — | — |

Rules:

- Bigger distance or mass → longer duration.
- Groups move together, then stagger by 2–6 frames; do not stagger everything by the same amount.
- Leave a beat of stillness after an important reveal.
- If a viewer must read it, it must be on screen about twice as long as you think.

## 5. Easing

| Situation | Curve |
|---|---|
| Arriving and settling | ease-out (cubic or quart) |
| Leaving | ease-in |
| Moving between two rest states | ease-in-out |
| Mechanical / continuous / looping | linear |
| Physical snap | spring, damping 14–22, stiffness 90–180 |
| Camera | very soft ease-in-out, long duration |

Never ease every property identically. Position, opacity, and rotation can share a curve; scale usually wants slightly tighter timing. Avoid bounce unless the brand is playful — it dates quickly and fights legibility.

[Source](https://github.com/aminghaseminia/blender-animation-skill/blob/a49faba42745e4ea89f1496f8156f4b82c266f32/skills/motion-design/SKILL.md) · [MIT](../aminghaseminia/LICENSE) · Excerpt
