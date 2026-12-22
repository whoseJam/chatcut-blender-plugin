import {
  mkdirSync,
  copyFileSync,
  readFileSync,
  writeFileSync,
  readdirSync,
} from "node:fs";
const read = (file) => readFileSync(file, "utf8");
const scenes = ["Threshold", "Harbor", "Helix", "Orbit", "Wave"];
const descriptions = JSON.parse(read("descriptions.json"));
const skills = new Map(),
  notices = [];
for (const folder of [
  "EL4CTEO",
  "RobLe3",
  "aminghaseminia",
  "arjun988",
  "mromidev",
]) {
  if (folder.startsWith(".")) continue;
  const dir = "skills/" + folder + "/";
  notices.push(folder + "\n" + read(dir + "LICENSE"));
  for (const file of readdirSync(dir)
    .filter((f) => f.endsWith(".md"))
    .sort()) {
    const [source, ...body] = read(dir + file).split("\n");
    const name = file.slice(0, -3);
    if (skills.has(name) || !descriptions[name])
      throw Error("Invalid skill: " + name);
    skills.set(name, {
      name,
      description: descriptions[name],
      content: body.join("\n").trim(),
    });
    notices.push(file + " " + source);
  }
}
function emit(file, entries) {
  writeFileSync(
    "src/" + file + ".ts",
    Object.entries(entries)
      .map(([k, v]) => "export const " + k + " = " + JSON.stringify(v))
      .join("\n") + "\n",
  );
}
emit("scripts", {
  scripts: Object.fromEntries(scenes.map((k) => [k, read(k + ".py")])),
  render: read("render.py"),
  guide: [
    "# Blender 4.5 · ChatCut",
    read("AGENT.md"),
    ...Array.from(skills.values(), (s) => "## " + s.name + "\n\n" + s.content),
    "# Credits",
    ...notices,
  ].join("\n\n"),
});
if (process.argv.includes("--agent")) {
  const dir = ".agent-src/";
  mkdirSync(dir, { recursive: true });
  for (const file of readdirSync("src").filter((f) => /\.tsx?$/.test(f)))
    copyFileSync("src/" + file, dir + file);
  const agent = {
    guide: read("AGENT.md").trim(),
    skills: [...skills.values()],
  };
  writeFileSync(
    dir + "plugin.json",
    JSON.stringify({ ...JSON.parse(read("src/plugin.json")), agent }, null, 2),
  );
}
