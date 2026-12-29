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
  for (const clip of ["voyage-v6", "outbound", "lunar-v6"]) await file(`references/Orion-${clip}.mp4`, "film");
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
  assert.deepEqual(rows[0].nodes.map(n => n.label), ["Film · 6", "Outbound", "Lunar Flyby"]);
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
