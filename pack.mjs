import {
  copyFileSync,
  existsSync,
  mkdirSync,
  readFileSync,
  readdirSync,
  writeFileSync,
} from "node:fs";
import { basename } from "node:path";

const read = (file) => readFileSync(file, "utf8");
const scenes = ["Threshold", "Harbor", "Helix", "Orbit", "Wave"];
const examples = {
  "glass-product-shot": "chatcut-blender-product/assets/Amber.py",
  "contact-motion": "chatcut-blender-deformation/assets/Glaze.py",
  "shot-continuity": "chatcut-blender-shots/assets/Relay.py",
};

// Keep one editable scene per template for local agents and packaged skills.
for (const [name, example] of Object.entries(examples)) {
  const dir = "skills/" + name + "/scripts";
  mkdirSync(dir, { recursive: true });
  copyFileSync(".agents/skills/" + example, dir + "/" + basename(example));
}

// The legacy media-pool action exports a single document for older hosts.
const guide = [read("AGENT.md")];
const notices = [];
for (const folder of readdirSync("skills").sort()) {
  const dir = "skills/" + folder + "/";
  if (existsSync(dir + "LICENSE"))
    notices.push(folder + "\n" + read(dir + "LICENSE"));
  if (!existsSync(dir + "SKILL.md")) continue;
  guide.push(
    "## " + folder,
    read(dir + "SKILL.md")
      .replace(/^---\r?\n[\s\S]*?\r?\n---\r?\n/, "")
      .trim(),
  );
  if (Object.hasOwn(examples, folder)) {
    guide.push(
      "```python\n" +
        read(".agents/skills/" + examples[folder]).trimEnd() +
        "\n```",
    );
  }
}
const entries = {
  scripts: Object.fromEntries(scenes.map((k) => [k, read(k + ".py")])),
  render: read("render.py"),
  guide: [...guide, "# Credits", ...notices].join("\n\n"),
};
writeFileSync(
  "src/scripts.ts",
  Object.entries(entries)
    .map(([k, v]) => "export const " + k + " = " + JSON.stringify(v))
    .join("\n") + "\n",
);
if (process.argv.includes("--legacy")) {
  const manifest = JSON.parse(read("plugin.json"));
  manifest.entries = Object.fromEntries(
    Object.entries(manifest.entries).map(([k, v]) => [k, basename(v)]),
  );
  writeFileSync("src/plugin.json", JSON.stringify(manifest, null, 2) + "\n");
}
