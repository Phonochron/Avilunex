import { cpSync, lstatSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import { basename, dirname, join } from "node:path";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const lock = require("./package-lock.json");
const evidence = require("./src/lib/evidence/snapshot.json");
const noticeDir = "out/notices";
const roots = ["next", "react", "react-dom", "next-themes", "recharts", "lucide-react", "@fontsource-variable/inter", "tailwindcss"];
const inventory = {};
const visited = new Set();
const pending = roots.map((name) => `node_modules/${name}`);

if (!lstatSync("out/index.html").isFile()) throw new Error("Build the showcase first.");
mkdirSync(noticeDir, { recursive: true });
while (pending.length) {
  const path = pending.pop();
  if (visited.has(path)) continue;
  visited.add(path);
  const pkg = JSON.parse(readFileSync(join(path, "package.json"), "utf8"));
  const notices = readdirSync(path, { withFileTypes: true })
    .filter((file) => file.isFile() && /^(licen[cs]e|notice|copying|copyright)/i.test(file.name));
  for (const file of notices) {
    const name = pkg.name.replaceAll("/", "_");
    cpSync(join(path, file.name), join(noticeDir, `${name}-${pkg.version}-${file.name}`));
  }
  inventory[`${pkg.name}@${pkg.version}`] = {
    name: pkg.name,
    version: pkg.version,
    license: pkg.license ?? null,
    noticeFiles: notices.length,
  };
  // Next's server dependency graph is outside the static browser bundle.
  if (pkg.name === "next") continue;
  for (const name of Object.keys(pkg.dependencies ?? {})) {
    let parent = path;
    while (parent !== "." && !lock.packages[join(parent, "node_modules", name).replaceAll("\\", "/")]) {
      parent = dirname(parent);
      if (basename(parent) === "node_modules") parent = dirname(parent);
    }
    pending.push(join(parent, "node_modules", name).replaceAll("\\", "/"));
  }
}

cpSync("node_modules/next/dist/compiled", join(noticeDir, "next-compiled"), {
  recursive: true,
  filter: (path) => lstatSync(path).isDirectory() || /^(licen[cs]e|notice|copying|copyright)(?:\.|$)/i.test(basename(path)),
});
writeFileSync(join(noticeDir, "inventory.json"), JSON.stringify(inventory, null, 2) + "\n");
writeFileSync(join(noticeDir, "attribution.txt"),
  `Avilunex 0.9.0 showcase\nRecorded Phase 9A evidence, schema ${evidence.schema_version}.\nSource reports: https://github.com/Phonochron/Avilunex/tree/${evidence.source_commit}/reports\nInter is distributed under the SIL Open Font License 1.1. See the accompanying notice.\n`,
);
