import type { PluginClientContext } from "@chatcut/plugin";
import "@chatcut/plugin/remote";
import { useEffect, useState, useSyncExternalStore } from "react";
import { Button } from "@chatcut/ui/button";
import {
  WorkspacePage,
  WorkspaceMessage,
  WorkspaceSection,
} from "@chatcut/ui/workspace-page";

export const inject = ["slots", "locale", "remote", "fileActions"];
export function apply(ctx: PluginClientContext) {
  const locale = ctx.locale!,
    slots = ctx.slots!,
    api = ctx.remote.blender;
  ctx.effect(() =>
    locale.register("blender", {
      zh: {
        intro: "用 Blender Python 创建动画，渲染为 MP4 并导入当前项目媒体池。",
        demo: "立体波浪 · 3 秒 · 720p",
        choose: "选择 .py",
        sample: "使用示例",
        run: "渲染并导入",
        cancel: "取消渲染",
        warn: "仅运行你信任的脚本。Python 可读写本机文件。",
        rendering: "正在渲染",
        stopping: "正在停止",
        cancelled: "已取消",
        importing: "正在导入",
        done: "已导入媒体池",
        failed: "操作失败",
        source: "场景脚本",
      },
      en: {
        intro:
          "Render Blender Python scenes to MP4 and import them into this project.",
        demo: "Wave · 3 s · 720p",
        choose: "Choose .py",
        sample: "Use demo",
        run: "Render and import",
        cancel: "Cancel render",
        warn: "Use trusted scripts only. Python can read and write local files.",
        rendering: "Rendering",
        stopping: "Stopping",
        cancelled: "Cancelled",
        importing: "Importing",
        done: "Imported into media",
        failed: "Failed",
        source: "Scene script",
      },
    }),
  );
  const t = locale.bind("blender");
  let script = "";
  function Panel() {
    useSyncExternalStore(locale.subscribe, locale.getSnapshot);
    const [file, setFile] = useState(script);
    const [state, set] = useState({ stage: "idle", detail: "" });
    const [pending, wait] = useState(false);
    const busy = ["rendering", "stopping", "importing"].includes(state.stage);
    function fail(e: unknown) {
      set({ stage: "failed", detail: String(e) });
    }
    async function invoke(action: () => ReturnType<typeof api.status>) {
      wait(true);
      try {
        const result = await action();
        if (result.ok) set(result.value);
        else fail(result.error.message);
      } catch (e) {
        fail(e);
      } finally {
        wait(false);
      }
    }
    useEffect(() => {
      void invoke(() => api.status());
    }, []);
    useEffect(() => {
      if (!busy || pending) return;
      const timer = setTimeout(() => void invoke(() => api.status()), 800);
      return () => clearTimeout(timer);
    }, [busy, pending, state]);
    function select(path: string) {
      script = path;
      setFile(path);
      set({ stage: "idle", detail: "" });
    }
    async function choose() {
      try {
        const [path] = await ctx.fileActions!.open({ extensions: ["py"] });
        if (path) select(path);
      } catch (e) {
        fail(e);
      }
    }
    return (
      <WorkspacePage
        title="Blender"
        description={t("intro")}
        footer={
          busy ? (
            <Button
              variant="outline"
              disabled={pending || state.stage !== "rendering"}
              onClick={() => void invoke(() => api.cancel())}
            >
              {t("cancel")}
            </Button>
          ) : (
            <Button
              disabled={pending}
              onClick={() => void invoke(() => api.start(file))}
            >
              {t("run")}
            </Button>
          )
        }
      >
        <WorkspaceSection title={t("source")} description={file || t("demo")}>
          <Button
            size="sm"
            variant="outline"
            disabled={busy || pending}
            onClick={choose}
          >
            {t("choose")}
          </Button>
          {file && (
            <Button
              size="sm"
              variant="ghost"
              disabled={busy || pending}
              onClick={() => select("")}
            >
              {t("sample")}
            </Button>
          )}
          <WorkspaceMessage>{t("warn")}</WorkspaceMessage>
        </WorkspaceSection>
        {state.stage !== "idle" && (
          <WorkspaceMessage
            style={{ overflowWrap: "anywhere", whiteSpace: "pre-wrap" }}
            tone={
              state.stage === "failed"
                ? "error"
                : state.stage === "done"
                  ? "success"
                  : "neutral"
            }
          >
            {t(state.stage)} {state.detail}
          </WorkspaceMessage>
        )}
      </WorkspacePage>
    );
  }
  slots.inject("workspace.panels", () =>
    slots.register(
      { id: "blender", name: "workspace.panels", label: "Blender" },
      Panel,
    ),
  );
}
