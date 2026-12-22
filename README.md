# Blender · Code2Video

在 ChatCut 编辑器打开「工作区 → Blender」。直接点「渲染并导入」运行内置示例，或选择本地 Wave.py 的副本，修改并保存后重新渲染。每次成功都会新增一个媒体池素材，可以拖到时间线。保留 ~/Movies/ChatCut Blender 中的原片。

## 给写代码的 AI 的提示词

请用 Blender 4.5 LTS 的 bpy 写一个可在后台执行的独立 Python 场景脚本。创建相机、几何体、材质、灯光和动画，设置活动相机、渲染引擎、分辨率、帧率和起止帧。使用偶数宽高。脚本只构建场景，由 ChatCut 插件渲染。不要调用 render、退出 Blender 或依赖窗口上下文。参考同目录 Wave.py。我要的画面是……

## 运行条件

本机已验证 macOS Apple Silicon、ChatCut 0.12.27 和 Blender 4.5.16。Python 具有本机文件访问权限，只运行已审核脚本。相对文件以所选脚本目录为工作目录。插件输出 H.264 MP4，不保留透明通道。取消只终止当前 Blender 进程，不撤销脚本已产生的其他文件操作。

## 构建

将 ChatCut Desktop 对应版本的 chatcut-plugin authoring kit 复制到 kit 目录，在 kit 中运行 npm install。回到仓库根目录运行 sh build.sh。它会从 Wave.py 和 render.py 生成 src/scripts.ts，使用配套 kit 检查并打包。修改内置示例或插件逻辑需重新安装 Blender.chatcutplugin。选择外部脚本无需重新打包。
