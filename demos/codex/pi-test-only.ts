import { lstatSync } from "node:fs";
import { resolve } from "node:path";
import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";

export default function testOnly(pi: ExtensionAPI) {
  pi.on("tool_call", (event, ctx) => {
    const blocked = { block: true, reason: "Only the exercise files may be read; only undo.test.cjs may be written." };
    const input = event.input.path;
    if (typeof input !== "string" || !["read", "write"].includes(event.toolName)) return blocked;

    const output = resolve(ctx.cwd, "undo.test.cjs");
    const target = resolve(ctx.cwd, input);
    const allowed = ["game.js", "index.html", "browser-harness.cjs", "undo.test.cjs"]
      .map((name) => resolve(ctx.cwd, name));
    if (!allowed.includes(target) || (event.toolName === "write" && target !== output)) return blocked;

    const stat = lstatSync(target, { throwIfNoEntry: false });
    if (stat && (!stat.isFile() || stat.nlink !== 1)) return blocked;
  });
}
