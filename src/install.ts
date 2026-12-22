import { arch, homedir, platform } from "node:os";
import { join } from "node:path";
import { createHash } from "node:crypto";
import { createReadStream } from "node:fs";
import { mkdir, mkdtemp, stat, rename, rm, access } from "node:fs/promises";
import { execFile } from "node:child_process";
import { promisify } from "node:util";

const run = promisify(execFile);
const downloads: Record<string, [number, string]> = {
  "macos-arm64": [
    311568732,
    "c5cd40979f30033bc55ca84fccd00f2c1ddebb1d2f41618f220ef1f596d8b0f6",
  ],
  "macos-x64": [
    339765379,
    "009e437b33e5e131340b8d91eb9005d69ef6f1c67eff1402953a7d40cf94638f",
  ],
  "windows-arm64": [
    254452237,
    "bfda6269e4b581bebaf84095ebeb25b61b76cec46db3e2ab94635cc7b769e23d",
  ],
  "windows-x64": [
    398426797,
    "e258e90a1ebc14798ad65b3426bc5f11f5e0e013541c61cc7c3ee9bbf4ca0ce6",
  ],
};
const mac = platform() === "darwin";
const target =
  (mac ? "macos" : platform() === "win32" ? "windows" : "other") + "-" + arch();
const version = "4.5.16";
const base = "blender-" + version + "-" + target;
const file = base + (mac ? ".dmg" : ".zip");
export const bytes = downloads[target]?.[0] || 0;
const root = join(homedir(), ".chatcut-blender");
const subpath = mac ? "Contents/MacOS/Blender" : "blender.exe";
export const privateBinary = join(root, base + (mac ? ".app" : ""), subpath);

export async function verify(archive: string, size: number, sha: string) {
  if ((await stat(archive)).size !== size)
    throw Error("Incomplete Blender download");
  const hash = createHash("sha256");
  for await (const part of createReadStream(archive)) hash.update(part);
  if (hash.digest("hex") !== sha) throw Error("Blender SHA-256 mismatch");
}

export async function install(
  signal: AbortSignal,
  progress: (stage: string, detail: string) => void,
) {
  if (!bytes) throw Error("Unsupported platform");
  await mkdir(root, { recursive: true });
  const temp = await mkdtemp(join(root, ".download-"));
  const archive = join(temp, file);
  const mount = join(temp, "volume");
  const win = join(process.env.SystemRoot || "C:\\Windows", "System32");
  let mounted = false;
  try {
    const timer = setInterval(() => {
      void stat(archive)
        .then(({ size }) =>
          progress("downloading", Math.floor((size * 100) / bytes) + "%"),
        )
        .catch(() => {});
    }, 500);
    try {
      await run(
        mac ? "/usr/bin/curl" : join(win, "curl.exe"),
        [
          "-q",
          "--http1.1",
          "--retry-all-errors",
          "--fail",
          "--silent",
          "--show-error",
          "--location",
          "--proto",
          "=https",
          "--retry",
          "2",
          "--connect-timeout",
          "25",
          "--speed-limit",
          "1024",
          "--speed-time",
          "60",
          "--output",
          archive,
          "https://download.blender.org/release/Blender4.5/" + file,
        ],
        { signal },
      );
    } finally {
      clearInterval(timer);
    }
    progress("verifying", "");
    await verify(archive, bytes, downloads[target][1]);
    signal.throwIfAborted();
    progress("unpacking", "");
    const staged = join(temp, mac ? "Blender.app" : base);
    if (mac) {
      await run("/usr/bin/hdiutil", [
        "attach",
        "-readonly",
        "-nobrowse",
        "-mountpoint",
        mount,
        archive,
      ]);
      mounted = true;
      await run("/usr/bin/ditto", [join(mount, "Blender.app"), staged], {
        signal,
      });
      await run("/usr/bin/codesign", ["--verify", staged], { signal });
    } else {
      await run(join(win, "tar.exe"), ["-xf", archive, "-C", temp], { signal });
    }
    signal.throwIfAborted();
    await access(join(staged, subpath));
    try {
      await rename(staged, join(root, base + (mac ? ".app" : "")));
    } catch (e) {
      if (
        !["EEXIST", "ENOTEMPTY"].includes(
          (e as NodeJS.ErrnoException).code || "",
        )
      )
        throw e;
      await access(privateBinary);
    }
  } finally {
    if (mounted) await run("/usr/bin/hdiutil", ["detach", mount]);
    await rm(temp, { recursive: true, force: true });
  }
}
