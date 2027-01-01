import { test } from "node:test";
import assert from "node:assert/strict";
import { spawn, spawnSync } from "node:child_process";
import { createInterface } from "node:readline";

import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { mkdtemp, mkdir, writeFile, rm, symlink, copyFile } from "node:fs/promises";

async function setup(t, player = false) {
  const cwd = await mkdtemp(join(tmpdir(), "orion-test-"));
  const app = join(cwd, ".air/apps/orion-pipeline");
  await mkdir(join(app, "vendor"), { recursive: true });
  for (const name of ["server.mjs", "page.html", "export_scene.py", "vendor/three.min.js", "player.js"])
    await copyFile(new URL(name, import.meta.url), join(app, name));
  if (player) {
    const preview = "../orion-player/1b.gz";
    await mkdir(dirname(join(app, preview)), { recursive: true });
    await copyFile(new URL(preview, import.meta.url), join(app, preview));
  }
  const child = spawn(process.execPath, [join(app, "server.mjs"), ...(player ? ["--player"] : [])], { cwd: app });
  t.after(async () => {
    child.stdin.end();
    await rm(cwd, { recursive: true, force: true });
  });
  const lines = createInterface({ input: child.stdout })[Symbol.asyncIterator]();
  let seq = 0;
  async function rpc(method, params = {}) {
    child.stdin.write(JSON.stringify({ jsonrpc: "2.0", id: ++seq, method, params }) + "\n");
    const msg = JSON.parse((await lines.next()).value);
    assert.equal(msg.id, seq);
    assert.ifError(msg.error);
    return msg.result;
  }
  const init = await rpc("initialize", { capabilities: { experimental: { "x-air-app": {} } } });
  assert.equal(init.capabilities.experimental["x-air-app"].version, "1.0.0");
  assert.equal(init.serverInfo.name, player ? "orion-player" : "orion-pipeline");
  async function file(path, value) {
    await mkdir(dirname(join(cwd, path)), { recursive: true });
    await writeFile(
      join(cwd, path),
      typeof value === "string" || Buffer.isBuffer(value) ? value : JSON.stringify(value),
    );
  }
  return { cwd, rpc, file, call: (name, args = {}) => rpc("tools/call", { name, arguments: args }) };
}

test("Orion Player can play the packaged 1B on a clean checkout without Blender", async (t) => {
  const { rpc, call } = await setup(t, true);
  const { tools } = await rpc("tools/list");
  const uri = tools.find((tool) => tool.name === "show")._meta.ui.resourceUri;
  assert.equal(uri, "ui://orion-player/main");
  const { contents } = await rpc("resources/read", { uri });
  assert.match(contents[0].text, /<html lang="ru" data-app="orion-player">/);
  assert.match(contents[0].text, /<title>Orion Player<\/title>/);
  const { shots } = (await call("show")).structuredContent;
  assert.deepEqual(
    shots.map((s) => s.id),
    ["1B"],
  );
  const [{ path, bundled }] = shots[0].nodes;
  assert.equal(bundled, true);
  const part = (await call("scene", { path, index: 0 })).structuredContent;
  assert.equal(part.count, 1);
  const { gunzipSync } = await import("node:zlib");
  const data = gunzipSync(Buffer.from(part.chunk, "base64"));
  const end = 4 + data.readUInt32LE(0);
  const meta = JSON.parse(data.toString("utf8", 4, end));
  assert.equal(meta.cameras.length, 60);
  assert.equal(meta.fps, 12);
  assert.equal(data.toString("ascii", end, end + 4), "glTF");
  assert.equal((await call("scene", { path, index: 1 })).isError, true);
  assert.equal((await call("preview", { path })).isError, true);
});

test("Player lists only viewable assets and distinguishes the local 1B from the shipped preview", async (t) => {
  const { file, call } = await setup(t, true);
  await file("film/draft/cut.py", 'SHOTS = "1a 1b 2b".split()');
  await file("renders/draft/scenes/1b.blend", "blend");
  await file("renders/draft/frames/1b/0001.png", "png");
  await file("models/performance/Mara-jump.blend", "blend");
  await file("renders/berth/01/take1.json", { request_id: "queued" });
  const { shots } = (await call("facts")).structuredContent;
  assert.deepEqual(
    shots.map((s) => s.id),
    ["1B", "2B"],
  );
  assert.deepEqual(
    shots[0].nodes.map((n) => n.path),
    [".air/apps/orion-player/1b.gz", "renders/draft/scenes/1b.blend", "renders/draft/frames/1b"],
  );
  assert.equal(shots[1].nodes[0].path, "models/performance/Mara-jump.blend");
});

test("Voyage camera pairs appear together even before the master is rendered", async (t) => {
  const { file, call } = await setup(t, true);
  await file("renders/voyage4/pass.blend", "scene");
  await file("renders/voyage2/station.blend", "scene");
  for (const take of ["surface", "scope", "pass", "depart.part"]) {
    await file(`renders/voyage5/reels/${take}.mp4`, "clip");
  }
  const shots = async () => (await call("facts")).structuredContent.shots.filter(s => s.id.startsWith("V"));
  const before = await shots();
  assert.deepEqual(before.map(s => s.id), ["V03"]);
  assert.deepEqual(before[0].nodes.map(n => n.label), ["Blender · pass", "Station", "surface", "scope", "pass"]);
  await file("references/Orion-voyage.mp4", "film");
  await file("references/Orion-voyage-v2.mp4", "film");
  await file("references/Orion-voyage-v3.mp4", "film");
  await file("references/Orion-incident.mp4", "clip");
  await file("references/Orion-voyage-v4.mp4", "film");
  await file("references/Orion-incident-v4.mp4", "clip");
  await file("references/Orion-voyage-v5.mp4", "film");
  await file("references/Orion-incident-v5.mp4", "clip");
  for (const take of ["entry", "call", "therapy", "wake", "iris"]) await file(`renders/voyage5/reels/${take}.mp4`, "clip");
  const after = await shots();
  assert.deepEqual(after.map(s => s.id), ["V00", "V03", "V05", "V06"]);
  assert.deepEqual(after[2].nodes.map(n => n.label), ["entry", "call"]);
  assert.deepEqual(after[3].nodes.map(n => n.label), ["therapy", "wake", "iris"]);
  assert.deepEqual(after[0].nodes.map(n => n.label), [
    "Film · 5", "Five Minutes to the Med Bay", "Film · 4", "Med Bay · 4", "Film · 3", "Med Bay · 3", "Film · 2", "First Cut",
  ]);
});

test("The sixth cut uses the wider Moon takes and groups outbound cameras in edit order", async (t) => {
  const { file, call } = await setup(t, true);
  for (const clip of [
    "voyage-v6", "lunar-watch", "outbound", "through-the-rail", "through-the-rail-anime", "through-the-rail-compare", "lunar-v6",
  ]) await file(`references/Orion-${clip}.mp4`, "film");
  await file("renders/voyage5/reels/surface.mp4", "clip");
  await file("renders/voyage5/reels/pass.mp4", "old");
  await file("renders/voyage6/pass.mp4", "new");
  await file("renders/voyage6/pass.blend", "scene");
  await file("film/outbound/cuts.json", [
    ["launch", 5, "Separation", "Beyond the Moon"], ["wing", 5, "Flanking stations"],
    ["stone", 5, "Meteoroid", "Crossing Track"],
  ]);
  for (const take of ["stone", "wing", "launch"]) await file(`renders/voyage6/reels/${take}.mp4`, "clip");
  const { shots } = (await call("facts")).structuredContent;
  const rows = shots.filter(s => s.id.startsWith("V"));
  assert.deepEqual(rows.map(s => s.id), ["V00", "V03", "V03A", "V03B"]);
  assert.deepEqual(rows[0].nodes.map(n => n.label), [
    "Film · 6", "The Other Left · Anime 480p", "Outbound", "Through the Rail · Kling 480p", "Through the Rail · Anime 480p",
    "Through the Rail · Comparison", "Lunar Flyby",
  ]);
  assert.deepEqual(rows[1].nodes.map(n => n.path), [
    "renders/voyage6/pass.blend", "renders/voyage5/reels/surface.mp4", "renders/voyage6/pass.mp4",
  ]);
  assert.deepEqual(rows[2].nodes.map(n => n.label), ["launch", "wing"]);
  assert.equal(rows[3].nodes[0].label, "stone");
});

test("Air advertises a read-only graph and loads its page with no media", async (t) => {
  const { rpc, call } = await setup(t);
  const { tools } = await rpc("tools/list");
  assert.ok(tools.every((tool) => tool.annotations.readOnlyHint && !tool.annotations.destructiveHint));
  const uri = tools.find((tool) => tool.name === "show")._meta.ui.resourceUri;
  const { contents } = await rpc("resources/read", { uri });
  assert.equal(contents[0].mimeType, "text/html;profile=mcp-app");
  assert.match(contents[0].text, /ui\/initialize/);
  assert.match(contents[0].text, /var Orion3D=/);
  assert.match(contents[0].text, /async function openViewport/);
  assert.equal((await call("scene", { path: "../not-a-shot.blend" })).isError, true);
  assert.deepEqual((await call("show")).structuredContent, { shots: [], warnings: [] });
});

test("Preview can seek to the final partial strip without reading past the cut", async (t) => {
  if (spawnSync("ffmpeg", ["-version"]).error?.code === "ENOENT") return t.skip("FFmpeg not installed");
  const { file, call } = await setup(t);
  const path = "renders/draft/frames/1b";
  const pixel = Buffer.from(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=",
    "base64",
  );
  await file("film/draft/cut.py", 'SHOTS = "1b".split()');
  for (let i = 1; i <= 7; i++) await file(path + "/000" + i + ".png", pixel);
  await call("facts");
  for (const [start, count] of [
    [0, 6],
    [6, 1],
  ]) {
    const result = await call("preview", { path, start });
    assert.ok(!result.isError, result.content[0].text);
    assert.equal(result.structuredContent.count, count);
    assert.equal(result.structuredContent.frames, 7);
    assert.equal(Buffer.from(result.structuredContent.jpeg, "base64").readUInt16BE(), 0xffd8);
  }
  assert.equal((await call("preview", { path, start: 7 })).isError, true);
});

test("Submission, empty download and local result stay distinct from an attempt", async (t) => {
  const { file, call } = await setup(t);
  const dir = "renders/berth/01/";
  await file(dir + "take1.attempt", "attempt");
  await file(dir + "take2.json", { request_id: "private", model: "model", input: { prompt: "hidden" } });
  await file(dir + "take2.mp4", "");
  await file(dir + "take3.json", "{");
  const pending = await call("facts");
  assert.doesNotMatch(JSON.stringify(pending), /private|hidden/);
  assert.deepEqual(pending.structuredContent.warnings, [dir + "take3.json"]);
  const nodes = pending.structuredContent.shots[0].nodes;
  assert.equal(nodes.length, 1);
  assert.equal(nodes[0].path, null);
  await file(dir + "take2.mp4", "download");
  assert.equal((await call("facts")).structuredContent.shots[0].nodes[0].path, dir + "take2.mp4");
});

test("The editorial order excludes retired folders and a frame gap limits playback", async (t) => {
  const { file, call } = await setup(t);
  await file("film/draft/cut.py", 'SHOTS = "1b 1a".split()');
  const dir = "renders/draft/frames/1b/";
  await file(dir + "notes.json", { title: "Test", fps: 12, frames: [{}, {}, {}] });
  await file(dir + "0001.png", "png");
  await file(dir + "0003.png", "png");
  await file("renders/draft/frames/5a/0001.png", "png");
  const { shots, warnings } = (await call("facts")).structuredContent;
  assert.deepEqual(
    shots.map((s) => s.id),
    ["1B", "1A"],
  );
  assert.equal(shots[0].nodes[0].frames, 1);
  assert.equal(warnings.length, 1);
});

test("Only discovered project media can be requested", async (t) => {
  const { file, call, cwd } = await setup(t);
  await file("secret", "test");
  await file("renders/lunar/nano.json", { request_id: "id" });
  await symlink(join(cwd, "secret"), join(cwd, "renders/lunar/nano.png"));
  const lunar = (await call("facts")).structuredContent.shots[0];
  assert.equal(lunar.nodes[0].stage, "detail");
  assert.equal(lunar.nodes[0].path, null);
  for (const path of ["renders/lunar/nano.png", "secret", "../secret", "/etc/passwd"]) {
    assert.equal((await call("preview", { path })).isError, true);
  }
});

test("Gamma follows the base cut and ties each numbered shot to its own handoffs", async (t) => {
  const { file, call } = await setup(t);
  await file(
    ".air/apps/orion-gamma/page.html",
    `
    const fps=24;
    const people=[['A'],['B']];
    add('before',0,10); add('before',1,20);
    add('fall',1,30); add('fall',0,40);
    for(let i=0;i<2;i++){
      if(i===1)add('return',i,23);
      add('pick',i,[57,38][i]); add('run',i,[30,25][i]); add('dock',i,[35,29][i]);
    }
    add('end',1,65);
  `,
  );
  await file("renders/gamma/G05/detail1.json", { request_id: "1" });
  await file("renders/gamma/G05/detail1.png", "download");
  await file("renders/gamma/G05/take1.json", { request_id: "2" });
  const { shots, warnings } = (await call("facts")).structuredContent;
  assert.deepEqual(warnings, []);
  assert.equal(shots.length, 12);
  assert.equal(shots[4].id, "G05");
  assert.equal(shots[4].nodes[0].start, 100);
  assert.equal(shots[4].nodes[1].path, "renders/gamma/G05/detail1.png");
  assert.equal(shots[4].nodes[2].path, null);
  assert.equal(shots[7].title, "Возврат");
  assert.equal(shots[8].nodes[0].start, 245);
});

test(
  "Blender exports a playable GLB and matching per-frame camera samples",
  {
    skip: !process.env.ORION_TEST_BLEND,
    timeout: 200000,
  },
  async (t) => {
    const { cwd, call, file } = await setup(t);
    const path = "renders/draft/scenes/1b.blend";
    await file("film/draft/cut.py", 'SHOTS = "1b".split()');
    await mkdir(join(cwd, "renders/draft/scenes"), { recursive: true });
    await copyFile(process.env.ORION_TEST_BLEND, join(cwd, path));
    await call("facts");
    const chunks = [];
    while (true) {
      const res = await call("scene", { path, index: chunks.length });
      assert.ok(!res.isError, res.content[0].text);
      const part = res.structuredContent;
      if (part.loading) {
        await new Promise((resolve) => setTimeout(resolve, 200));
        continue;
      }
      chunks.push(Buffer.from(part.chunk, "base64"));
      if (chunks.length === part.count) break;
    }
    const { gunzipSync } = await import("node:zlib");
    const data = gunzipSync(Buffer.concat(chunks));
    const end = 4 + data.readUInt32LE(0);
    const meta = JSON.parse(data.toString("utf8", 4, end));
    assert.equal(meta.cameras.length, meta.frames);
    assert.equal(meta.cameras[0][0].length, 16);
    assert.equal(meta.cameras[0][1].length, 16);
    assert.ok(meta.fps > 0);
    assert.equal(data.toString("ascii", end, end + 4), "glTF");
    const json = JSON.parse(data.toString("utf8", end + 20, end + 20 + data.readUInt32LE(end + 12)));
    assert.ok(json.meshes.length > 0);
    assert.ok(json.animations[0].channels.length > 0);
    assert.equal(json.images, undefined);
  },
);

test("Cut 9 exposes the close-ups, flight and Blender sets alongside earlier cuts", async (t) => {
  const { file, call } = await setup(t, true);
  for (const clip of [
    "voyage-v9", "scenes-v9", "portraits-v9", "awakening-v9", "lunar-v9",
    "voyage-v8", "scenes-v8", "portraits-v8", "awakening-v8", "lunar-v8", "docking-v8",
    "voyage-v7", "lunar-v7", "docking-v7", "voyage-v6",
  ])
    await file(`references/Orion-${clip}.mp4`, "film");
  await file("renders/voyage9/Orion-faces-compare.mp4", "comparison");
  await file("renders/voyage9/Orion-lunar-compare.mp4", "comparison");
  for (const set of ["portrait", "base", "awake"])
    await file(`renders/voyage9/${set}.blend`, "scene");
  for (const set of ["portrait", "base", "orbit", "rcs", "awake"])
    await file(`renders/voyage8/${set}.blend`, "scene");
  for (const set of ["watch", "strip", "capture"])
    await file(`renders/voyage7/${set}.blend`, "scene");
  await file("renders/voyage7/Orion-capture-compare.mp4", "comparison");
  const { shots } = (await call("facts")).structuredContent;
  const labels = id => shots.find(s => s.id === id).nodes.map(n => n.label);
  assert.deepEqual(labels("V00"), [
    "Film · 9", "Selected Scenes · 9", "Faces · 8 vs 9", "Yan and Ilya · 9", "Mara · 9", "Lunar Flyby · 9",
    "Lunar Flyby · 8 vs 9",
    "Film · 8", "Selected Scenes · 8", "Yan and Ilya · 8", "Mara · 8", "Lunar Flyby · 8", "Scout Capture · 8",
    "Film · 7", "Lunar Watch · 7", "Scout Capture · 7", "Scout Capture · 6 vs 7", "Film · 6",
  ]);
  assert.deepEqual(labels("V03"), [
    "Blender · portrait · 9", "Blender · base · 9",
    "Blender · portrait", "Blender · base", "Blender · orbit", "Blender · rcs",
    "Blender · watch", "Blender · strip", "Blender · capture",
  ]);
  assert.deepEqual(labels("V06"), ["Blender · awake · 9", "Blender · awake"]);
});

test("Cut 10 leads the edit list and links its three camera sets", async (t) => {
  const { file, call } = await setup(t, true);
  for (const clip of ["voyage-v10", "scenes-v10", "voyage-v9"])
    await file(`references/Orion-${clip}.mp4`, "film");
  await file("renders/voyage10/Orion-camera-compare.mp4", "comparison");
  for (const set of ["limb", "watch", "approach"])
    await file(`renders/voyage10/${set}.blend`, "scene");
  const { shots } = (await call("facts")).structuredContent;
  const labels = id => shots.find(s => s.id === id).nodes.map(n => n.label);
  assert.deepEqual(labels("V00"), ["Film · 10", "Selected Scenes · 10", "Camera · 9 vs 10", "Film · 9"]);
  assert.deepEqual(labels("V02"), ["Blender · limb · 10"]);
  assert.deepEqual(labels("V03"), ["Blender · watch · 10", "Blender · approach · 10"]);
});

test("Cut 11 exposes the joint section, emergency coverage and shelter", async (t) => {
  const { file, call } = await setup(t, true);
  for (const clip of ["voyage-v11", "incident-v11", "shield-v11", "voyage-v10"])
    await file(`references/Orion-${clip}.mp4`, "film");
  await file("renders/voyage11/A07.png", "drawing");
  await file("renders/voyage11/Orion-emergency-compare.mp4", "comparison");
  for (const set of ["sector", "section", "alarm", "descent", "call", "hold", "ward"])
    await file(`renders/voyage11/${set}.blend`, "scene");
  const { shots } = (await call("facts")).structuredContent;
  const labels = id => shots.find(s => s.id === id).nodes.map(n => n.label);
  assert.deepEqual(labels("V00"), [
    "Film · 11", "Emergency and Med Bay · 11", "Shield Assembly · 11", "Emergency · 10 vs 11", "Film · 10",
  ]);
  assert.deepEqual(labels("V01"), ["A07 · joint section", "Blender · sector · 11", "Blender · section · 11"]);
  assert.deepEqual(labels("V05"), [
    "Blender · alarm · 11", "Blender · descent · 11", "Blender · call · 11", "Blender · hold · 11",
  ]);
  assert.deepEqual(labels("V06"), ["Blender · ward · 11"]);
});

test("Cut 12 exposes both edits and new cameras ahead of the previous cut", async (t) => {
  const { file, call } = await setup(t, true);
  for (const clip of ["voyage-v12", "incident-v12", "voyage-v11"])
    await file(`references/Orion-${clip}.mp4`, "film");
  await file("renders/voyage12/Orion-emergency-compare.mp4", "comparison");
  for (const set of ["grip", "contact", "bedside"])
    await file(`renders/voyage12/${set}.blend`, "scene");
  const { shots } = (await call("facts")).structuredContent;
  const labels = id => shots.find(s => s.id === id).nodes.map(n => n.label);
  assert.deepEqual(labels("V00"), [
    "Film · 12", "Emergency and Med Bay · 12", "Emergency · 11 vs 12", "Film · 11",
  ]);
  assert.deepEqual(labels("V05"), ["Blender · grip · 12", "Blender · contact · 12"]);
  assert.deepEqual(labels("V06"), ["Blender · bedside · 12"]);
});

test("Cut 13 offers the tank, flight, emergency and new camera moves", async (t) => {
  const { file, call } = await setup(t, true);
  for (const clip of ["voyage-v13", "tank-v13", "lunar-v13", "incident-v13", "voyage-v12"])
    await file(`references/Orion-${clip}.mp4`, "film");
  await file("renders/voyage13/Orion-camera-compare.mp4", "comparison");
  for (const set of ["tank", "flight", "grip", "contact", "bedside"])
    await file(`renders/voyage13/${set}.blend`, "scene");
  const { shots } = (await call("facts")).structuredContent;
  const labels = id => shots.find(s => s.id === id).nodes.map(n => n.label);
  assert.deepEqual(labels("V00"), [
    "Film · 13", "Tank 06B · 13", "Lunar Flyby · 13", "Emergency and Med Bay · 13",
    "Camera · 12 vs 13", "Film · 12",
  ]);
  assert.deepEqual(labels("V02"), ["Blender · tank · 13"]);
  assert.deepEqual(labels("V03"), ["Blender · flight · 13"]);
  assert.deepEqual(labels("V05"), ["Blender · grip · 13", "Blender · contact · 13"]);
  assert.deepEqual(labels("V06"), ["Blender · bedside · 13"]);
});

test("The window edit plays independently of the full film", async (t) => {
  const { file, call } = await setup(t, true);
  for (const clip of ["lunar-v14", "watch-v14", "lunar-v13"])
    await file(`references/Orion-${clip}.mp4`, "film");
  await file("renders/voyage14/window.blend", "scene");
  const { shots } = (await call("facts")).structuredContent;
  const labels = id => shots.find(s => s.id === id).nodes.map(n => n.label);
  assert.deepEqual(labels("V00"), ["Lunar Flyby · 14", "Lunar Watch · 14", "Lunar Flyby · 13"]);
  assert.deepEqual(labels("V03"), ["Blender · window · 14"]);
});

test("Cut 15 stows the boom before the passage replay", async (t) => {
  const { file, call } = await setup(t, true);
  for (const clip of ["voyage-v15", "laser-v15", "deflection-v15"])
    await file(`references/Orion-${clip}.mp4`, "film");
  await file("renders/voyage15/boom.blend", "scene");
  await file("renders/voyage15/L01.png", "profile");
  await file("film/outbound/cuts.json", [
    ["turret", 4, "Station", "Three Pulses"], ["shutter"], ["recoil"], ["miss"], ["quiet"],
  ]);
  for (const take of ["turret", "shutter", "recoil", "miss", "quiet"])
    await file(`renders/voyage6/reels/${take}.mp4`, "old");
  for (const take of ["raise15", "iris15", "stow15", "miss"])
    await file(`renders/voyage15/reels/${take}.mp4`, "new");
  const { shots } = (await call("facts")).structuredContent;
  assert.deepEqual(shots.find(s => s.id === "V00").nodes.map(n => n.label),
    ["Film · 15", "Laser · 15", "Deflection · 15"]);
  assert.deepEqual(shots.find(s => s.id === "V03A").nodes.map(n => n.path), [
    "renders/voyage15/boom.blend", "renders/voyage15/L01.png", "renders/voyage15/reels/raise15.mp4",
    "renders/voyage15/reels/iris15.mp4", "renders/voyage6/reels/recoil.mp4",
    "renders/voyage15/reels/stow15.mp4", "renders/voyage15/reels/miss.mp4",
  ]);
});

test("Cut 16 shows the lateral crossing and the uninterrupted take with the deck camera", async (t) => {
  const { file, call } = await setup(t, true);
  for (const clip of ["voyage-v16", "lunar-v16", "watch-v16", "single-v16", "voyage-v15"])
    await file(`references/Orion-${clip}.mp4`, "film");
  await file("renders/voyage16/deck.blend", "scene");
  const { shots } = (await call("facts")).structuredContent;
  const labels = id => shots.find(s => s.id === id).nodes.map(n => n.label);
  assert.deepEqual(labels("V00"), [
    "Film · 16", "Lunar Flyby · 16", "Lunar Watch · 16", "One Take · 16", "Film · 15",
  ]);
  assert.deepEqual(labels("V03"), ["Blender · deck · 16"]);
});

test("Cut 17 opens on the wide shot and returns to a fixed view of the rim", async (t) => {
  const { file, call } = await setup(t, true);
  for (const clip of ["voyage", "laser", "deflection", "tank", "lunar", "incident"])
    await file(`references/Orion-${clip}-v17.mp4`, "film");
  await file("references/Orion-voyage-v16.mp4", "film");
  await file("renders/voyage17/Orion-camera-compare.mp4", "comparison");
  for (const scene of ["tank", "flight", "grip", "contact", "bedside", "boom"])
    await file(`renders/voyage17/${scene}.blend`, "set");
  await file("film/outbound/cuts.json", [
    ["turret", 4, "Station", "Three Pulses"], ["shutter"], ["recoil"], ["miss"], ["quiet"],
  ]);
  for (const take of ["turret", "shutter", "recoil", "miss", "quiet"])
    await file(`renders/voyage6/reels/${take}.mp4`, "earlier");
  for (const take of ["raise15", "iris15", "stow15", "miss"])
    await file(`renders/voyage15/reels/${take}.mp4`, "previous");
  for (const take of ["bow17", "lift17", "glass17", "shut17", "park17"])
    await file(`renders/voyage17/reels/${take}.mp4`, "current");
  const { shots } = (await call("facts")).structuredContent;
  const labels = id => shots.find(s => s.id === id).nodes.map(n => n.label);
  assert.deepEqual(labels("V00"), [
    "Film · 17", "Laser · 17", "Deflection · 17", "Tank 06B · 17", "Lunar Flyby · 17",
    "Emergency and Med Bay · 17", "Camera · 16 vs 17", "Film · 16",
  ]);
  assert.deepEqual(labels("V03A"), [
    "Blender · laser · 17", "bow17", "lift17", "glass17", "recoil", "shut17", "park17", "miss",
  ]);
  assert.deepEqual(labels("V02"), ["Blender · tank · 17"]);
  assert.deepEqual(labels("V03"), ["Blender · flight · 17"]);
  assert.deepEqual(labels("V05"), ["Blender · grip · 17", "Blender · contact · 17"]);
  assert.deepEqual(labels("V06"), ["Blender · bedside · 17"]);
});

test("Cut 18 lists the surface take and both native cameras", async (t) => {
  const { file, call } = await setup(t, true);
  for (const clip of ["voyage-v18", "lunar-v18", "surface-v18", "watch-v18", "voyage-v16"])
    await file(`references/Orion-${clip}.mp4`, "film");
  for (const set of ["prime", "flight"]) await file(`renders/voyage18/${set}.blend`, "scene");
  const { shots } = (await call("facts")).structuredContent;
  const labels = id => shots.find(s => s.id === id).nodes.map(n => n.label);
  assert.deepEqual(labels("V00"), [
    "Film · 18", "Lunar Flyby · 18", "Surface · 400 mm · 18", "Lunar Watch · 18", "Film · 16",
  ]);
  assert.deepEqual(labels("V03"), ["Blender · 400 mm · 18", "Blender · port pass · 18"]);
});

test("Cut 19 replaces only the Scout 02 replay when the new reel exists", async (t) => {
  const { file, call } = await setup(t, true);
  for (const clip of ["voyage", "inspection", "deflection"])
    await file(`references/Orion-${clip}-v19.mp4`, "film");
  await file("film/outbound/cuts.json", [["near", 3, "Crossing", "Three Pulses"], ["miss"]]);
  await file("renders/voyage6/reels/near.mp4", "before");
  await file("renders/voyage15/reels/miss.mp4", "before");
  for (const name of ["inspection.blend", "lights.png", "shell.png", "reels/miss19.mp4"])
    await file("renders/voyage19/" + name, "after");
  const { shots } = (await call("facts")).structuredContent;
  const labels = id => shots.find(s => s.id === id).nodes.map(n => n.label);
  assert.deepEqual(labels("V00"), ["Film · 19", "Inspection lights · 19", "Deflection · 19"]);
  assert.deepEqual(labels("V03A"), [
    "near", "Blender · inspection · 19", "Inspection lights", "Hull · 165 mm", "miss19",
  ]);
});

test("Cut 20 keeps both primes and the tracking alternate available", async (t) => {
  const { file, call } = await setup(t, true);
  for (const clip of ["voyage", "lunar", "prime", "lenses", "surface", "tracking"])
    await file(`references/Orion-${clip}-v20.mp4`, "film");
  await file("references/Orion-voyage-v19.mp4", "film");
  for (const version of [18, 20]) await file(`renders/voyage${version}/prime.blend`, "scene");
  const { shots } = (await call("facts")).structuredContent;
  const labels = id => shots.find(s => s.id === id).nodes.map(n => n.label);
  assert.deepEqual(labels("V00"), [
    "Film · 20", "Lunar Flyby · 20", "1,200 mm · 20", "400 vs 1,200 mm · 20",
    "Surface · 20", "Lunar Flyby · tracking · 20", "Film · 19",
  ]);
  assert.deepEqual(labels("V03"), ["Blender · 1,200 mm · 20", "Blender · 400 mm · 18"]);
});

test("Cut 21 adds the departure and replaces the four deep-space exteriors", async (t) => {
  const { file, call } = await setup(t, true);
  for (const clip of ["voyage", "launch", "departure", "flight", "cutoff"])
    await file(`references/Orion-${clip}-v21.mp4`, "film");
  await file("renders/voyage21/lighting.png", "still");
  await file("renders/voyage21/Orion-lighting-compare.mp4", "comparison");
  await file("film/outbound/cuts.json", [["alone", 6, "Day 72", "Outbound"]]);
  await file("renders/voyage6/reels/alone.mp4", "old");
  for (const k of ["release", "ignite", "alone", "burn", "stern", "depart"]) {
    await file(`renders/voyage21/${k}.blend`, "scene");
    await file(`renders/voyage21/reels/${k}21.mp4`, "reel");
  }
  for (const k of ["burn", "stern", "console", "depart"])
    await file(`renders/voyage5/reels/${k}.mp4`, "previous");
  const { shots } = (await call("facts")).structuredContent;
  const labels = id => shots.find(s => s.id === id).nodes.map(n => n.label);
  assert.deepEqual(labels("V00"), [
    "Film · 21", "Earth Departure · 21", "Earth Orbit · 21", "Deep Space · 21", "Engine Cutoff · 21",
    "Hull lighting · 20 vs 21", "Lighting · 20 vs 21",
  ]);
  assert.deepEqual(labels("V02"), ["Blender · release · 21", "release21", "Blender · ignite · 21", "ignite21"]);
  assert.deepEqual(labels("V03A"), ["Blender · alone · 21", "alone21"]);
  assert.deepEqual(labels("V04"), ["Blender · burn · 21", "burn21"]);
  assert.deepEqual(labels("V07"), ["Blender · stern · 21", "stern21", "console", "Blender · depart · 21", "depart21"]);
});

test("Cut 22 keeps all seat panoramas and the launch in edit order", async (t) => {
  const { file, call } = await setup(t, true);
  for (const clip of ["voyage-v22", "launch-v22", "voyage-v21"])
    await file(`references/Orion-${clip}.mp4`, "film");
  for (const name of ["release", "ignite"])
    await file(`renders/voyage21/reels/${name}21.mp4`, "exterior");
  for (const name of ["desks", "taps", "yan", "optics", "mara", "lens", "home"])
    await file(`renders/voyage22/reels/${name}22.mp4`, "interior");
  await file("renders/voyage22/decks.blend", "scene");
  await file("renders/voyage22/earth.png", "panorama");
  for (let i = 1; i <= 4; i++) await file(`renders/voyage22/seat${i}.png`, "panorama");
  const { shots } = (await call("facts")).structuredContent;
  const nodes = id => shots.find(s => s.id === id).nodes;
  assert.deepEqual(nodes("V00").map(n => n.label), ["Film · 22", "Earth Departure · 22", "Film · 21"]);
  assert.deepEqual(nodes("V02").filter(n => n.panorama).map(n => n.label),
    ["Earth · 360°", "D1 · Li Yan · 360°", "D1 · Ilya · 360°", "D6 · Mara · 360°", "D1 · Crew 04 · 360°"]);
  assert.deepEqual(nodes("V02").filter(n => !n.panorama).map(n => n.label),
    ["release21", "Blender · D1 + D6 · 22", "desks22", "taps22", "yan22", "optics22", "mara22", "ignite21", "lens22", "home22"]);
});

test("Cut 23 shows one engine start, inside D1, before the exterior under thrust", async (t) => {
  const { file, call } = await setup(t, true);
  for (const clip of ["voyage-v23", "launch-v23", "gravity-v23", "voyage-v22"])
    await file(`references/Orion-${clip}.mp4`, "film");
  await file("renders/voyage21/reels/ignite21.mp4", "previous ignition");
  await file("renders/voyage22/reels/mara22.mp4", "before");
  await file("renders/voyage22/reels/lens22.mp4", "after");
  await file("renders/voyage22/reels/home22.mp4", "previous return");
  await file("renders/voyage23/gravity.blend", "scene");
  await file("renders/voyage23/returning.blend", "return");
  for (const name of ["gravity", "drive", "home"])
    await file(`renders/voyage23/reels/${name}23.mp4`, "launch");
  const { shots } = (await call("facts")).structuredContent;
  const labels = id => shots.find(s => s.id === id).nodes.map(n => n.label);
  assert.deepEqual(labels("V00"), ["Film · 23", "Earth Departure · 23", "D1 · First weight · 23", "Film · 22"]);
  assert.deepEqual(labels("V02"), ["mara22", "Blender · D1 · 23", "gravity23", "drive23", "lens22",
    "Blender · D1 return · 23", "home23"]);
});

test("Living aboard keeps partial deck renders separate from the departure edit", async (t) => {
  const { file, call } = await setup(t, true);
  await file("renders/voyage22/seat1.png", "old");
  await file("docs/evidence/living/board.png", "board");
  for (const name of ["seat1.png", "cabin360.png", "evening.png", "seat3.png", "Orion-Living.blend"])
    await file("renders/living/" + name, "study");
  const { shots } = (await call("facts")).structuredContent;
  const nodes = id => shots.find(s => s.id === id).nodes;
  assert.deepEqual(nodes("V02").map(n => n.path), ["renders/voyage22/seat1.png"]);
  assert.deepEqual(nodes("V04").filter(n => n.panorama).map(n => n.label),
    ["D1 · Li Yan · 360°", "D2 · Cabin 02 · 360°", "D6 · Mara · 360°"]);
  assert.deepEqual(nodes("V04").filter(n => !n.panorama).map(n => n.label),
    ["Living aboard · Six decks", "D2 · Evening", "Blender · Living aboard"]);
});
