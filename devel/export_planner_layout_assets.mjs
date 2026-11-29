#!/usr/bin/env node
/** Export the Brick Track Planner artwork used by the public show-map generator. */

import childProcess from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const { values } = parseArgs({
  options: {
    check: { type: "boolean" },
    planner: { type: "string" },
  },
});
const planner = path.resolve(values.planner ?? path.join(root, "..", "brick-track-planner"));
const output = path.join(root, "data/show_layouts/planner_assets.json");
const tsx = path.join(planner, "node_modules/.bin/tsx");
const ids = [
  "lego:rc-s16",
  "bricktracks:r104",
  "bricktracks:r120",
  "trixbrix:s32",
  "bricktracks:s08",
  "bricktracks:s04",
  "trixbrix:s02",
  "trixbrix:s01",
];

const program = `// @ts-nocheck
import childProcess from "node:child_process";
import catalog from "./data/catalog.json" with { type: "json" };
import { baseplatePattern, partDrawing } from "./src/scene_appearance.ts";
import {
  sleeperHalfWidth,
  sleeperSpacing,
  trackRailOffset,
} from "./src/scene_drawing.ts";
import { composePose, poseConnectingPorts } from "./src/project.ts";

class Element {
  constructor(name) { this.name = name; this.attributes = new Map(); this.children = []; this.parent = undefined; }
  setAttribute(name, value) { this.attributes.set(name, String(value)); }
  getAttribute(name) { return this.attributes.get(name) ?? null; }
  append(...nodes) { for (const node of nodes) { node.parent = this; this.children.push(node); } }
  remove() { if (this.parent) this.parent.children = this.parent.children.filter((node) => node !== this); }
}
globalThis.document = { createElementNS: (_namespace, name) => new Element(name) };

function escape(value) {
  return String(value)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}
function xml(node) {
  const attributes = [...node.attributes.entries()].map(([key, value]) => \` \${key}="\${escape(value)}"\`).join("");
  return \`<\${node.name}\${attributes}>\${node.children.map(xml).join("")}</\${node.name}>\`;
}
function descendants(node) { return node.children.flatMap((child) => [child, ...descendants(child)]); }
function pose(point) {
  const angle = ((point.angle % 360) + 360) % 360;
  return [Number(point.x.toFixed(8)), Number(point.y.toFixed(8)), Number(angle.toFixed(8))];
}
const parts = {};
for (const id of ${JSON.stringify(ids)}) {
  const part = catalog.parts.find((candidate) => candidate.id === id);
  if (!part) throw new Error(\`Missing planner catalog part: \${id}\`);
  const symbolId = \`planner-\${id.replace(/[^a-z0-9]+/gi, "-")}\`;
  const definitions = new Element("defs");
  partDrawing(definitions, symbolId, part);
  const models = descendants(definitions).filter(
    (node) => node.getAttribute("data-track-model"),
  );
  for (const node of models) node.remove();
  const entries = {};
  for (const port of part.ports) {
    const place = poseConnectingPorts(port, { x: 0, y: 0, angle: 0 });
    const exit = part.ports.find((candidate) => candidate.id !== port.id);
    entries[port.id] = { place: pose(place), exit: pose(composePose(exit, place)) };
  }
  parts[id] = {
    symbol_id: symbolId,
    svg: definitions.children.map(xml).join(""),
    entries,
    footprint: part.footprint.map((point) => [point.x, point.y]),
  };
}
const baseplate = baseplatePattern("planner-baseplate", {
  pattern: "solid",
  color: "classic-green",
});
const revision = childProcess.execFileSync("git", ["rev-parse", "HEAD"], { encoding: "utf8" }).trim();
console.log(JSON.stringify({
  revision,
  attribution: {
    source: "Brick Track Planner compact schematic renderer",
    notes: [
      "Schematic rails, ties, catalog geometry, and baseplate pattern.",
      "Detailed LDraw model artwork is intentionally omitted.",
      "Set --track-compact:inline and --track-sleepers:inline to show ties.",
    ].join(" "),
    license: [
      "AGPL-3.0 for the renderer; catalog source acknowledgements remain",
      "in Brick Track Planner data/CATALOG_SOURCES.md",
    ].join(" "),
  },
  gauge: trackRailOffset * 2,
  sleeper_spacing: sleeperSpacing,
  sleeper_half_width: sleeperHalfWidth,
  plate_size: 32,
  baseplate_svg: xml(baseplate),
  parts,
}, null, 2));
`;

if (!fs.existsSync(tsx)) {
  throw new Error(
    `Brick Track Planner tsx runner is missing: ${tsx}. Use --planner /path/to/brick-track-planner.`,
  );
}
const generated = childProcess.execFileSync(tsx, ["--eval", program], {
  cwd: planner,
  encoding: "utf8",
});
if (values.check) {
  if (!fs.existsSync(output) || fs.readFileSync(output, "utf8") !== generated) {
    throw new Error("Planner artwork is stale. Run devel/export_planner_layout_assets.mjs.");
  }
} else {
  fs.mkdirSync(path.dirname(output), { recursive: true });
  fs.writeFileSync(output, generated);
}
