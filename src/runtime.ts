import { accessSync, constants, statSync } from "node:fs";
import { homedir, platform } from "node:os";
import { join, delimiter, isAbsolute } from "node:path";

export function findBlender(
  privateBinary: string,
  env = process.env,
  home = homedir(),
  os = platform(),
) {
  const apps = ["Blender 4.5.app", "Blender.app"].flatMap((name) =>
    [join(home, "Applications"), "/Applications"].map((dir) =>
      join(dir, name, "Contents/MacOS/Blender"),
    ),
  );
  const exe = os === "win32" ? "blender.exe" : "blender";
  const dirs = (env.PATH || "").split(delimiter).filter(isAbsolute);
  const defaults =
    os === "darwin"
      ? apps
      : os === "win32"
        ? [
            join(
              env.ProgramFiles || "C:\\Program Files",
              "Blender Foundation",
              "Blender 4.5",
              exe,
            ),
          ]
        : ["/usr/bin/blender", "/snap/bin/blender"];
  return [
    env.BLENDER_BIN,
    privateBinary,
    ...defaults,
    ...dirs.map((d) => join(d, exe)),
  ].find((file): file is string => {
    if (!file || !isAbsolute(file)) return false;
    try {
      accessSync(file, constants.X_OK);
      return statSync(file).isFile();
    } catch {
      return false;
    }
  });
}
