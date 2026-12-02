import { execFileSync } from "node:child_process";
import { existsSync, readdirSync, renameSync, unlinkSync } from "node:fs";
import { join } from "node:path";
import { cwd, execPath } from "node:process";

const staging = ".next/cache/showcase-export";
const files = (dir) => readdirSync(dir, { recursive: true, withFileTypes: true })
  .filter((entry) => !entry.isDirectory());
if (existsSync("out") || existsSync(staging)) {
  throw new Error("Move the previous showcase output before exporting.");
}

execFileSync(execPath, ["node_modules/next/dist/bin/next", "build"], {
  stdio: "inherit",
  env: {
    ...process.env,
    NEXT_PUBLIC_APP_MODE: "showcase",
    AVILUNEX_NEXT_DIST_DIR: staging,
  },
});

// Next copies public/ to the export. Keep those local-mode files out of out/.
for (const entry of files("public")) {
  const relative = join(entry.parentPath ?? entry.path, entry.name).slice("public".length + 1);
  unlinkSync(join(cwd(), staging, relative));
}
renameSync(staging, "out");
await import("./showcase-notices.mjs");
