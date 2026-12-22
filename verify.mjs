import assert from "node:assert/strict";
import { readFileSync, readdirSync } from "node:fs";
import { basename } from "node:path";

const read = (path) => readFileSync(path, "utf8");
const pkg = JSON.parse(read(process.argv[2] ?? "Blender-agent.chatcutplugin"));
assert.deepEqual(pkg.manifest, JSON.parse(read("plugin.json")));
assert.equal(pkg.agent.guide, read("AGENT.md").trim());
const expected = readdirSync("skills")
  .filter((name) => readdirSync("skills/" + name).includes("SKILL.md"))
  .sort();
assert.deepEqual(
  pkg.agent.skills.map((skill) => skill.name),
  expected,
);
const examples = new Map();
for (const dir of readdirSync(".agents/skills")) {
  const path = ".agents/skills/" + dir + "/assets/";
  for (const file of readdirSync(path).filter((f) => f.endsWith(".py")))
    examples.set(file, read(path + file));
}
for (const skill of pkg.agent.skills) {
  const md = read("skills/" + skill.name + "/SKILL.md");
  assert.equal(
    skill.content,
    md.replace(/^---\r?\n[\s\S]*?\r?\n---\r?\n/, "").trim(),
  );
  for (const file of skill.files ?? []) {
    const name = basename(file.path);
    assert.equal(file.path, "scripts/" + name);
    assert.equal(file.content, examples.get(name));
    assert.ok(!skill.content.includes(file.content));
    examples.delete(name);
  }
}
assert.equal(examples.size, 0);
console.log(
  "Verified",
  expected.length,
  "skills and all shared scene templates.",
);
