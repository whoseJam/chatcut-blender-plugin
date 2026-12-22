import type { PluginHostContext } from "@chatcut/plugin";
import { Remote, TypertRemoteService } from "@deepseek-ai/dsh-typert-protocol";
import { spawn, type ChildProcess } from "node:child_process";
import { existsSync, mkdirSync, statSync, rmSync } from "node:fs";
import { homedir } from "node:os";
import { basename, join, dirname } from "node:path";
import { randomUUID } from "node:crypto";
import { Wave, render } from "./scripts";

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

  @Remote status(): { stage: string; detail: string } {
    return this.state;
  }
  @Remote cancel(): { stage: string; detail: string } {
    if (this.child && this.state.stage === "rendering") {
      this.state = { stage: "stopping", detail: "" };
      this.child.kill("SIGKILL");
    }
    return this.state;
  }
  @Remote start(script: string): { stage: string; detail: string } {
    if (this.child || this.disposed || this.state.stage === "importing")
      return this.state;
    try {
      if (script && (!script.endsWith(".py") || !statSync(script).isFile()))
        throw Error("Invalid Python file");
      const binary = [
        join(homedir(), "Applications/Blender 4.5.app"),
        "/Applications/Blender.app",
        join(homedir(), "Applications/Blender.app"),
      ]
        .map((p) => join(p, "Contents/MacOS/Blender"))
        .find((p) => existsSync(p));
      const dir = join(homedir(), "Movies", "ChatCut Blender");
      mkdirSync(dir, { recursive: true });
      const output = join(
        dir,
        (script ? basename(script, ".py") : "Wave") +
          "-" +
          randomUUID().slice(0, 8) +
          ".mp4",
      );
      const args = [
        "-b",
        "--factory-startup",
        "--disable-autoexec",
        "--python-exit-code",
        "1",
        ...(script ? ["--python", script] : ["--python-expr", Wave]),
        "--python-expr",
        render,
        "--",
        output,
      ];
      const child = (this.child = spawn(binary || "blender", args, {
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
      child.once("close", async (code) => {
        this.child = undefined;
        try {
          if (this.disposed || this.state.stage === "stopping") {
            this.state = { stage: "cancelled", detail: "" };
            rmSync(output, { force: true });
            return;
          }
          if (code !== 0 || !statSync(output).size) {
            rmSync(output, { force: true });
            throw Error(log.slice(-900) || "Blender exited " + code);
          }
          this.state = { stage: "importing", detail: output };
          await this.host.assets!.import({
            source: { type: "file", path: output },
            type: "video",
            skipTranscription: true,
          });
          this.state = { stage: "done", detail: output };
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
export const inject = ["typert", "assets"];
export function apply(ctx: PluginHostContext) {
  ctx.plugin(Blender);
}
