---
name: shot-continuity
description: "连续动作的多机位硬切、切点检查，含三镜头机械装配脚本"
---

### 多机位与剪辑节奏

先选观众必须看懂的事件，再记录每个机位能提供的新信息。比如 24 fps 的四秒装配动画，可以让 1–32 帧交代零件相对位置，33–60 帧看清锁合，61–96 帧揭示整机。物体沿同一时间轴运动。

在 Blender 中，给每个机位创建相机并用时间标记切换。下面的相机变量代表已经摆好、朝向目标的相机对象。

```python
scene.camera = wide
for frame, camera in [(1, wide), (33, close), (61, reveal)]:
    scene.timeline_markers.new(camera.name, frame=frame).camera = camera
```

每个切点检查前一帧、当帧、后一帧。若观众错过锁合，先区分是看不见、时间太短还是切镜遮住了接触。分别测试调整机位、延长停留或移动切点。锁定配音或节拍时优先调整机位。整段按目标帧率播放，确认解决了原问题。

需要完整场景时，按需读取 `scripts/Relay.py`。

[Source](https://github.com/remi-kailli/blender-procedural-animation-skill/blob/0b13fe9cdc30b79fc08aee9e1c29b2e395c67ede/skills/three-d-mise-en-scene/SKILL.md) · [MIT](../remi-kailli/LICENSE) · Adapted for Blender 4.5 and ChatCut
