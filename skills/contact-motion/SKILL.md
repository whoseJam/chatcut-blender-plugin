---
name: contact-motion
description: "糖浆、软物接触和可跳帧形变，含焦糖浇注的绝对形态键脚本"
---

### 接触、形变与跳帧

为动作标出接近、首次接触、保持、离开。只用实际发生的阶段。写清接触面和允许变形的部分。手拿杯子时用杯柄局部坐标记握点，饼干移动时用饼面局部坐标记焦糖落点。

在接触面上选锚点 P 和单位法线 N，在运动物上选对应点 Q。把三者换到同一空间，沿法线的距离是 `dot(Q-P,N)`。距离持续为正可能悬空，显著为负需检查穿透。软物可允许压缩，刚性接触还要检查切向滑动。用实际物体尺寸和屏幕放大率决定容差。

焦糖广告可将液柱底端和积液中心绑定到同一落点。顶点数与次序不变时，用绝对形态键保存形状，再给形态键数据块的 `eval_time` 打键。需要分裂、飞溅等真实流体行为时，验证求解器缓存能否在新进程复现目标帧。换序看接触前一帧、接触帧和后一帧，再从片尾跳回接触帧。

需要完整场景时，按需读取 `scripts/Glaze.py`。

[Source](https://github.com/remi-kailli/blender-procedural-animation-skill/blob/0b13fe9cdc30b79fc08aee9e1c29b2e395c67ede/skills/three-d-hands-contacts/SKILL.md) · [MIT](../remi-kailli/LICENSE) · Adapted for Blender 4.5 and ChatCut
