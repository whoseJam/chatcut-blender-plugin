# Blender for ChatCut

![临界之门 · 海上巨环前的红披风旅人](art/Threshold.jpg)

**临界之门**　潮水淹没了山口。最后一个人走到断崖边，海上的巨环再次亮起。

[观看 4 秒原片](https://github.com/whoseJam/chatcut-blender-plugin/releases/download/v0.3.1/Threshold.mp4)　·　[打开场景源码](Threshold.py)　·　[下载插件](https://github.com/whoseJam/chatcut-blender-plugin/releases/download/v0.3.1/Blender.chatcutplugin)

在 ChatCut 里描述镜头，让 Agent 写场景。用本机 Blender 渲染，预览图和视频直接回到媒体池。封面和下方动画均由 Blender 实机渲染。封面取自第 38 帧，使用更高采样。

## 第一个镜头

1. 下载并在 ChatCut 插件管理中安装 `Blender.chatcutplugin`。打开项目，在媒体池空白处右键，找到 **Blender**。
2. 如果看到 **下载并设置 Blender 4.5 LTS**，点击后等待校验完成，再打开同一菜单。已有可用 Blender 时直接进入下一步。
3. 选择 **渲染示例 → 立体波浪**，快速验证出片。想重现封面，选择 **临界之门**。渲染期间可以查看进度或取消。
4. 把媒体池里的 MP4 拖进时间线。每次渲染都会生成新文件，方便比较不同版本。

## 用自然语言改镜头

**当前兼容版**　在媒体池空白处右键，选择 **Blender → 添加创作指南供 AI 引用**。在对话中 @ 引用新增的 **Blender Guide.md**，再说出你的想法。

> 做一条 4 秒的香水广告。黑色背景，琥珀玻璃瓶占画面三分之二。镜头缓慢靠近，最后一秒一道窄光扫过瓶肩。按当前时间线画幅创建场景，保存为 shot.py 素材。

Agent 需要能向项目添加文件素材。检查生成的脚本后，右键素材选择 **Blender → 预览一帧**，先看一张中间帧。满意后选择 **渲染并导入**。已有本地 .blend 或 .py 文件也可以直接通过媒体池的 Blender 菜单打开。

**目录版（0.4.0 源码）**　需要包含 [ChatCut #14158](https://github.com/ChatCut-Inc/chatcut/pull/14158) 的 Desktop 和配套构建器。旧版 0.3.1 的下载链接保留在上方。直接 @Blender 时，Agent 会收到[创作指南](AGENT.md)和 [Skill 目录](skills)，再按场景读取正文。例如上面的广告可以组合摄影和布光两项。插件更新后需要重新引用。引用插件不会运行 Python。

## 三个可直接改写的镜头

从当前源码构建的插件带有 17 项技能。兼容版把三个完整 Python 场景放在指南中。目录版按需读取对应的 scripts 文件。使用仓库的本地 Agent 也可以从 [.agents/skills](.agents/skills) 选用对应模板。

| 产品扫光 | 形变与接触 | 多机位硬切 |
| --- | --- | --- |
| ![琥珀瓶](art/Amber.jpg) | ![焦糖铺开](art/Glaze.jpg) | ![铜环装配](art/Relay.jpg) |
| [glass-product-shot](skills/glass-product-shot/SKILL.md) | [contact-motion](skills/contact-motion/SKILL.md) | [shot-continuity](skills/shot-continuity/SKILL.md) |
| [Amber.py](.agents/skills/chatcut-blender-product/assets/Amber.py) · 移动窄光、相机跟焦 | [Glaze.py](.agents/skills/chatcut-blender-deformation/assets/Glaze.py) · 固定拓扑、绝对形态键 | [Relay.py](.agents/skills/chatcut-blender-shots/assets/Relay.py) · 共享动作、三个切入点 |

例如「做一个 3 秒焦糖淋在饼干上的微距镜头。把接触点放在画面中间，最后一秒放慢铺开的速度。」模板用参数曲面控制形状，没有求解流体。三张预览均来自 Blender 4.5.16，模板可作为独立 .py 文件交给插件。

## 更多实机镜头

![临界之门 · 动画预览](art/Threshold.gif)

| [光纤结](Helix.py) | [日蚀星轨](Orbit.py) |
| --- | --- |
| ![光纤结](art/Helix.gif) | ![日蚀星轨](art/Orbit.gif) |
| [归帆](Harbor.py) | [立体波浪](Wave.py) |
| ![归帆](art/Harbor.gif) | ![立体波浪](art/Wave.gif) |

[下载五条 MP4](https://github.com/whoseJam/chatcut-blender-plugin/releases/tag/v0.3.1)

## 本机运行与安全

- 插件不内置 Blender。优先使用环境变量 `BLENDER_BIN` 指定的绝对路径，然后检查插件私有安装、常用目录和 PATH。建议使用 Blender 4.5 LTS，其他版本的 Python API 可能有差异。
- 仅在你选择下载时获取 Blender 官方 4.5.16 安装包，校验文件大小与 SHA-256，安装到 `~/.chatcut-blender`。支持 macOS 和 Windows 的 x64、ARM64 下载。已在 Apple Silicon 实测，其他平台尚未实机验证。
- **仅运行可信文件。** 预览同样会执行场景脚本。Python 能以本机用户权限访问文件和网络。渲染在本机进行，聊天内容的处理取决于所选 Agent。
- 保留 `~/Movies/ChatCut Blender/` 中的源媒体。若导入失败，可在这里查找渲染结果。使用外部贴图的工程建议先打包资源。

## 构建与贡献

准备与目标 ChatCut 版本匹配的插件 authoring kit，在可写副本中安装其依赖。兼容版在仓库根目录运行以下命令。

```sh
CHATCUT_KIT=/path/to/kit sh build.sh
```

目录版直接使用仓库根目录的 `plugin.json`、`AGENT.md` 和 `skills/*/SKILL.md`。`pack.mjs` 准备场景、共享模板及兼容版指南。由 ChatCut 构建器解析 YAML 元数据并打包附件。

```sh
node pack.mjs
P="$PWD"
cd "$CHATCUT_REPO"
pnpm plugin:author build "$P" --out "$P/Blender-agent.chatcutplugin"
cd "$P"
node verify.mjs
```

新增场景时请提供独立的后台 bpy 脚本和实渲预览。脚本只构建场景，由 [render.py](render.py) 统一负责输出。修改 Skill 后请同步检查目录描述和许可。

## 来源

[skills](skills) 收录以下项目的 MIT 授权节选与改编。每份文档末尾链接到固定版本，许可随源码和打包指南分发。

[arjun988](https://github.com/arjun988/blender-skills) · [EL4CTEO](https://github.com/EL4CTEO/blender-skills) · [RobLe3](https://github.com/RobLe3/cc-blender-skill) · [aminghaseminia](https://github.com/aminghaseminia/blender-animation-skill) · [mromidev](https://github.com/mromidev/claude-blender-skills) · [Rémi Carbonne / Kailli](https://github.com/remi-kailli/blender-procedural-animation-skill)
