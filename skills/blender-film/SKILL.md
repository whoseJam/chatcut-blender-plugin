---
name: blender-film
description: "规划电影镜头与场景制作流程"
---

Rule: **at night the sky doesn't light the scene - practical lights do.** Dark gradient sky with city glow, LED street lamps,
lit windows, car head/tail lights, red traffic signals, blue-tinted fog with a touch of emission, wet asphalt with puddles.
- First attempt failed (orange fog everywhere, glowing blocks instead of windows).
- The fix: **the facade textures already know where the glass is** - glass is smooth, walls are rough. Use the roughness map as
  the window mask (`roughness < 0.3`), then light a random subset per window cell: warm, cool, off.

[Source](https://github.com/mromidev/claude-blender-skills/blob/567116bf3514ce0e469c2cb5cb04fa974fca217a/skills/blender-film/SKILL.md) · [MIT](../mromidev/LICENSE) · Excerpt
