# 在 ChatCut 里制作 Blender 镜头

根据简报确定主体、动作、镜头、时长和交付画幅。按任务选择相关指南，例如产品反光用 blender-lighting-lookdev，推轨用 camera-cinematography，循环节奏用 motion-design。已有场景时优先保留用户的设计。不要要求用户粘贴 Python。

需要完整脚本起点时，玻璃产品扫光选 glass-product-shot，焦糖浇注等可跳帧形变选 contact-motion，连续动作跨机位硬切选 shot-continuity。按简报调整主体、镜头、帧率与时长。确认需要物理模拟时，说明参数动画与实际求解的区别。

## 生成场景

- 创建独立的 Blender 4.5 LTS 后台 bpy 脚本，以 bpy.ops.wm.read_factory_settings(use_empty=True) 初始化，在初始化之后获取场景。创建几何体、材质、灯光、活动相机和动画关键帧。
- 对齐时间线的偶数宽高、帧率和时长，设置 resolution_percentage=100、fps、fps_base 和包含首尾的帧范围。无缝循环把闭合键放在最后一帧之后。
- 检查首、中、末帧的构图、相机裁切、运动方向和焦点。插件负责输出，脚本不要自行渲染、访问外部文件、联网或安装依赖。

## 交付

可用时调用 push_asset，传入 type="file"、filename="shot.py" 和包含完整脚本的 text，保存为当前项目的文件素材。告知用户检查脚本后右键素材，选择 Blender → 预览一帧或渲染并导入。缺少 Blender 时可先选择下载并设置。保存场景和完成渲染是两个步骤，仅在媒体池确有成片后报告视频已导入。
