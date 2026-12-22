import type { PluginHostContext } from "@chatcut/plugin";
import { Remote, TypertRemoteService } from "@deepseek-ai/dsh-typert-protocol";
import { spawn, type ChildProcess } from "node:child_process";
import { writeFileSync, mkdirSync, statSync, rmSync } from "node:fs";
import { homedir } from "node:os";
import { basename, join, dirname, isAbsolute } from "node:path";
import { randomUUID } from "node:crypto";
import { install, bytes, privateBinary } from "./install";
import { findBlender } from "./runtime";
import { scripts, render, guide } from "./scripts";

type State = { stage: string; detail: string };
export class Blender extends TypertRemoteService {
  private state: State = { stage: "idle", detail: "" };
  private child?: ChildProcess;
  private disposed = false;
  constructor(private host: PluginHostContext) {
    super(host, "blender");
    host.effect(() => () => {
      this.disposed = true;
      this.cancel();
    });
  }

  private download?: AbortController;
  @Remote runtime(): { path: string; bytes: number } {
    return { path: findBlender(privateBinary) || "", bytes };
  }
  @Remote setup(): { stage: string; detail: string } {
    if (
      this.download ||
      this.child ||
      this.disposed ||
      this.state.stage === "importing"
    )
      return this.state;
    if (findBlender(privateBinary))
      return (this.state = { stage: "installed", detail: "" });
    const controller = (this.download = new AbortController());
    this.state = { stage: "downloading", detail: "0%" };
    void install(controller.signal, (stage, detail) => {
      this.state = { stage, detail };
    })
      .then(() => {
        this.state = { stage: "installed", detail: "" };
      })
      .catch((e) => {
        this.state = controller.signal.aborted
          ? { stage: "cancelled", detail: "" }
          : { stage: "failed", detail: String(e) };
      })
      .finally(() => {
        this.download = undefined;
      });
    return this.state;
  }
  @Remote status(): { stage: string; detail: string } {
    return this.state;
  }
  @Remote cancel(): { stage: string; detail: string } {
    this.download?.abort();
    if (this.child && this.state.stage === "rendering") {
      this.state = { stage: "stopping", detail: "" };
      this.child.kill("SIGKILL");
    }
    return this.state;
  }
  @Remote async addGuide(): Promise<string> {
    const dir = join(
      homedir(),
      "Movies",
      "ChatCut Blender",
      "Guides",
      randomUUID(),
    );
    mkdirSync(dir, { recursive: true });
    const path = join(dir, "Blender Guide.md");
    writeFileSync(path, guide, { flag: "wx" });
    return (
      await this.host.assets!.import({
        type: "file",
        source: { type: "file", path },
      })
    ).assetId;
  }
  @Remote async fromAsset(
    assetId: string,
    preview: boolean,
  ): Promise<{ stage: string; detail: string }> {
    const result = await this.host.assets!.resolve(assetId);
    if (result.status !== "ready" || result.source.type !== "file")
      throw Error("Scene unavailable: " + result.status);
    const { project } = await this.host.project!.read();
    const asset = project.assets[assetId];
    if (asset?.type !== "file") throw Error("Scene unavailable");
    return this.launch(
      result.source.path,
      "",
      preview,
      asset.originalFilename || asset.filename,
    );
  }
  @Remote start(
    script: string,
    template: string,
    preview: boolean,
  ): { stage: string; detail: string } {
    return this.launch(script, template, preview, script);
  }
  private launch(
    script: string,
    template: string,
    preview: boolean,
    filename: string,
  ): State {
    if (
      this.download ||
      this.child ||
      this.disposed ||
      this.state.stage === "importing"
    )
      return this.state;
    try {
      const binary = findBlender(privateBinary);
      if (!binary) return (this.state = { stage: "missing", detail: "" });
      const blend = filename.toLowerCase().endsWith(".blend");
      if (
        script &&
        (!isAbsolute(script) ||
          (!blend && !filename.toLowerCase().endsWith(".py")) ||
          !statSync(script).isFile())
      )
        throw Error("Invalid Blender scene");
      if (!script && !Object.hasOwn(scripts, template))
        throw Error("Select a scene");
      const dir = join(homedir(), "Movies", "ChatCut Blender");
      mkdirSync(dir, { recursive: true });
      const label = script
        ? basename(filename).replace(/\.(py|blend)$/i, "")
        : template;
      const stem = join(
        dir,
        label.replace(/[^a-zA-Z0-9_一-龥-]/gu, "_").slice(0, 60) +
          "-" +
          randomUUID().slice(0, 12),
      );
      const output = stem + (preview ? ".jpg" : ".mp4");

      const args = [
        "-b",
        "--factory-startup",
        "--disable-autoexec",
        "--python-exit-code",
        "1",
        ...(blend
          ? [script]
          : script
            ? ["--python", script]
            : ["--python-expr", scripts[template as keyof typeof scripts]]),
        "--python-expr",
        render,
        "--",
        output,
      ];
      const child = (this.child = spawn(binary, args, {
        cwd: script ? dirname(script) : dir,
      }));
      this.state = { stage: "rendering", detail: "" };
      let log = "";
      const read = (chunk: string) => {
        log = (log + chunk).slice(-4096);
        const frame = [...log.matchAll(/CCFRAME (\d+) (\d+)\s/g)].pop();
        if (frame && this.state.stage === "rendering")
          this.state.detail = frame[1] + " / " + frame[2];
      };
      child.stdout.setEncoding("utf8").on("data", read);
      child.stderr.setEncoding("utf8").on("data", read);
      child.once("error", (e) => {
        log = e.message;
      });
      child.once("close", async (exitCode) => {
        this.child = undefined;
        try {
          if (this.disposed || this.state.stage === "stopping") {
            this.state = { stage: "cancelled", detail: "" };
            rmSync(output, { force: true });
            return;
          }
          if (exitCode !== 0 || !statSync(output).size) {
            rmSync(output, { force: true });
            throw Error(log.slice(-900) || "Blender exited " + exitCode);
          }
          this.state = { stage: "importing", detail: output };
          await this.host.assets!.import({
            source: { type: "file", path: output },
            type: preview ? "image" : "video",
            skipTranscription: true,
          });
          this.state = { stage: preview ? "still" : "done", detail: output };
        } catch (e) {
          this.state = {
            stage: "failed",
            detail:
              String(e) +
              (this.state.stage === "importing" ? " " + output : ""),
          };
        }
      });
    } catch (e) {
      this.state = { stage: "failed", detail: String(e) };
    }
    return this.state;
  }
}
export const inject = ["typert", "assets", "project"];
export function apply(ctx: PluginHostContext) {
  ctx.plugin(Blender);
}
