import type { PluginClientContext, MenuAction } from "@chatcut/plugin";
import "@chatcut/plugin/remote";
import { useSyncExternalStore } from "react";
import { Button } from "@chatcut/ui/button";

const messages = {
  zh: {
    open: "打开本机文件并渲染…",
    run: "渲染并导入",
    preview: "预览一帧",
    examples: "渲染示例",
    guide: "添加创作指南供 AI 引用",
    guideDone: "Blender Guide.md 已添加到媒体池，可在对话中 @ 引用。",
    trust: "仅运行可信脚本，Python 可读写本机文件",
    setup: "下载并设置 Blender 4.5 LTS",
    missing: "请安装 Blender 4.5 LTS 后重试",
    installed: "Blender 已就绪，请重新选择渲染命令",
    downloading: "正在下载",
    verifying: "正在校验",
    unpacking: "正在安装",
    failed: "操作失败",
    rendering: "渲染中",
    stopping: "正在停止",
    importing: "正在导入",
    done: "视频已导入媒体池",
    still: "中间帧已导入媒体池",
    cancelled: "已取消",
    cancel: "取消",
    Threshold: "临界之门",
    Harbor: "归帆",
    Orbit: "日蚀星轨",
    Helix: "光纤结",
    Wave: "立体波浪",
  },
  en: {
    open: "Render a local file…",
    run: "Render and import",
    preview: "Preview one frame",
    examples: "Render a sample",
    guide: "Add guide for the Agent",
    guideDone: "Mention Blender Guide.md from the media pool in your chat.",
    trust: "Trusted files only. Python can read and write local files.",
    setup: "Get Blender 4.5 LTS",
    missing: "Install Blender 4.5 LTS and try again",
    installed: "Blender is ready. Choose a render action to start.",
    downloading: "Downloading",
    verifying: "Verifying",
    unpacking: "Installing",
    failed: "Failed",
    rendering: "Rendering",
    stopping: "Stopping",
    importing: "Importing",
    done: "Video added to the media pool",
    still: "Middle frame added to the media pool",
    cancelled: "Cancelled",
    cancel: "Cancel",
    Threshold: "Threshold",
    Harbor: "Last boat home",
    Orbit: "Eclipse",
    Helix: "Light weave",
    Wave: "Wave",
  },
};
const active = [
  "downloading",
  "verifying",
  "unpacking",
  "rendering",
  "stopping",
  "importing",
];
export const inject = [
  "contextMenus",
  "locale",
  "remote",
  "project",
  "slots",
  "fileActions",
];
export function apply(ctx: PluginClientContext) {
  const menus = ctx.contextMenus!,
    locale = ctx.locale!,
    slots = ctx.slots!,
    api = ctx.remote.blender;
  ctx.effect(() => locale.register("blender", messages));
  const t = locale.bind("blender");
  let state = { stage: "idle", detail: "" };
  const listeners = new Set<() => void>();
  const subscribe = (listener: () => void) => {
    listeners.add(listener);
    return () => {
      listeners.delete(listener);
    };
  };
  let timer: ReturnType<typeof setTimeout> | undefined;
  let disposed = false;
  ctx.effect(() => () => {
    disposed = true;
    clearTimeout(timer);
  });
  function error(e: unknown) {
    menus.notify(
      "Blender · " + t("failed") + " · " + String(e).slice(-320),
      false,
    );
  }
  async function track(call: ReturnType<typeof api.status>) {
    try {
      const result = await call;
      if (disposed) return;
      if (!result.ok) throw Error(result.error.message);
      state = result.value;
      listeners.forEach((fn) => fn());
      clearTimeout(timer);
      if (active.includes(state.stage))
        timer = setTimeout(() => void track(api.status()), 900);
      else if (state.stage === "failed") error(state.detail);
      else if (state.stage !== "idle")
        menus.notify("Blender · " + t(state.stage), state.stage !== "missing");
    } catch (e) {
      if (!disposed) {
        state = { stage: "idle", detail: "" };
        listeners.forEach((fn) => fn());
        error(e);
      }
    }
  }
  function Progress() {
    const current = useSyncExternalStore(subscribe, () => state);
    useSyncExternalStore(locale.subscribe, locale.getSnapshot);
    if (!active.includes(current.stage)) return null;
    const cancel = ["rendering", "downloading"].includes(current.stage);
    return (
      <Button
        variant="ghost"
        size="sm"
        disabled={!cancel}
        onClick={() => void track(api.cancel())}
      >
        Blender · {t(current.stage)}{" "}
        {current.stage === "importing" ? "" : current.detail}{" "}
        {cancel ? " × " + t("cancel") : ""}
      </Button>
    );
  }
  slots.inject("editor.header.actions", () =>
    slots.register(
      { id: "blender-progress", name: "editor.header.actions" },
      Progress,
    ),
  );
  function action(
    id: string,
    label: string,
    run: () => Promise<void>,
  ): MenuAction {
    return {
      id: "blender-" + id,
      label,
      run: async () => {
        try {
          await run();
        } catch (e) {
          error(e);
        }
      },
    };
  }
  async function commands(assetId?: string): Promise<MenuAction[]> {
    const children: MenuAction[] = [];
    if (active.includes(state.stage)) {
      if (["rendering", "downloading"].includes(state.stage))
        children.push(action("cancel", t("cancel"), () => track(api.cancel())));
      else
        children.push({
          id: "blender-status",
          label: t(state.stage),
          disabled: true,
        });
    } else {
      const runtime = await api.runtime();
      if (!runtime.ok)
        return [
          {
            id: "blender-offline",
            label: "Blender · " + runtime.error.message,
            disabled: true,
          },
        ];
      if (!runtime.value.path) {
        if (runtime.value.bytes)
          children.push(
            action(
              "setup",
              t("setup") +
                " · " +
                Math.ceil(runtime.value.bytes / 1000000) +
                " MB",
              () => track(api.setup()),
            ),
          );
        else
          children.push({
            id: "blender-missing",
            label: t("missing"),
            disabled: true,
          });
      } else if (assetId) {
        children.push(
          { id: "blender-trust", label: t("trust"), disabled: true },
          action("preview", t("preview"), () =>
            track(api.fromAsset(assetId, true)),
          ),
          action("render", t("run"), () =>
            track(api.fromAsset(assetId, false)),
          ),
        );
      } else {
        children.push(
          {
            id: "blender-examples",
            label: t("examples"),
            children: ["Threshold", "Harbor", "Helix", "Orbit", "Wave"].map(
              (k) => action(k, t(k), () => track(api.start("", k, false))),
            ),
          },
          { id: "blender-trust", label: t("trust"), disabled: true },
          action("open", t("open"), async () => {
            const [path] = await ctx.fileActions!.open({
              extensions: ["py", "blend"],
            });
            if (path) await track(api.start(path, "", false));
          }),
        );
      }
    }
    if (!assetId)
      children.push(
        action("guide", t("guide"), async () => {
          const r = await api.addGuide();
          if (!r.ok) throw Error(r.error.message);
          menus.notify(t("guideDone"), true);
        }),
      );
    return [{ id: "blender", label: "Blender", children }];
  }
  ctx.effect(() =>
    menus.register({
      id: "blender-library",
      target: "assetLibrary",
      order: 80,
      resolve: () => commands(),
    }),
  );
  ctx.effect(() =>
    menus.register({
      id: "blender-scene",
      target: "asset",
      order: 80,
      resolve: ({ assetId }) => {
        const a = ctx.project!.getSnapshot().assets[assetId];
        if (
          a?.type !== "file" ||
          !/[.](py|blend)$/i.test(a.originalFilename || a.filename)
        )
          return [];
        return commands(assetId);
      },
    }),
  );
}
