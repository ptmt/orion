import { readFile, readdir, stat, realpath, mkdtemp, rm } from "node:fs/promises";
import { resolve, sep, join } from "node:path";
import { createInterface } from "node:readline";
import { execFile } from "node:child_process";
import { existsSync } from "node:fs";
import { tmpdir } from "node:os";
import { fileURLToPath } from "node:url";
import { gzip } from "node:zlib";
import { promisify } from "node:util";

// Air may launch the project server from the enclosing workspace.
const root = await realpath(new URL("../../../", import.meta.url));
const run = promisify(execFile);
const env = {
  ...process.env,
  PATH: `/opt/homebrew/bin:/usr/local/bin:${process.env.HOME}/.local/bin:${process.env.PATH}`,
};
const playerOnly = process.argv[2] === "--player";
const appId = playerOnly ? "orion-player" : "orion-pipeline";
const title = playerOnly ? "Orion Player" : "Orion Pipeline";
const page = `ui://${appId}/main`;
const bundledShot = ".air/apps/orion-player/1b.gz";
const mimeType = "text/html;profile=mcp-app";

async function local(path) {
  const full = resolve(root, path);
  if (!full.startsWith(root + sep)) return;
  try {
    if ((await realpath(full)) === full) return full;
  } catch (error) {
    if (!["ENOENT", "ENOTDIR"].includes(error.code)) throw error;
  }
}
async function exists(path) {
  const file = await local(path);
  const info = file && (await stat(file).catch(() => null));
  return Boolean(info?.isFile() && info.size);
}
async function files(dir) {
  const folder = await local(dir);
  return folder && (await stat(folder)).isDirectory() ? (await readdir(folder)).sort() : [];
}
async function read(path) {
  const file = await local(path);
  if (file && (await stat(file)).size < 2_000_000) return readFile(file, "utf8");
}

async function scan() {
  const shots = [];
  const warnings = [];
  async function json(path) {
    try {
      return JSON.parse(await read(path));
    } catch {
      warnings.push(path);
    }
  }
  function shot(group, id, title) {
    const row = { group, id, title, nodes: [] };
    shots.push(row);
    return row;
  }
  async function asset(row, stage, label, path) {
    if (await exists(path)) row.nodes.push({ stage, label, path });
  }
  async function jobs(row, dir, pattern, stage = "animation") {
    for (const name of (await files(dir)).filter((n) => pattern.test(n))) {
      const record = dir + "/" + name;
      const job = await json(record);
      if (typeof job?.request_id !== "string" || !job.request_id.trim()) continue;
      const label = name.slice(0, -5);
      const output = dir + "/" + label + (stage === "detail" ? ".png" : ".mp4");
      const path = (await exists(output)) ? output : null;
      row.nodes.push({ stage, label, record, model: job.model, path });
    }
  }

  async function frames(row, stage, label, path, fps, expected) {
    const names = (await files(path)).filter((f) => /^\d{4}\.png$/.test(f));
    if (!names.length) return;
    const gap = names.findIndex((f, i) => Number.parseInt(f, 10) !== i + 1);
    const count = gap < 0 ? names.length : gap;
    const partial = gap >= 0 || (expected != null && count !== expected);
    if (partial) warnings.push(path + " · неполная последовательность");
    if (count) row.nodes.push({ stage, label, path, frames: count, fps, partial, expected });
  }

  // The separate interactive cut is a variant, not the breakfast scene in cut.py.
  const gammaPath = ".air/apps/orion-gamma/page.html";
  const gamma = await read(gammaPath);
  if (gamma) {
    const people = [...(gamma.match(/const people=\[([\s\S]*?)\];/)?.[1] ?? "").matchAll(/\['([^']+)'/g)].map(
      (m) => m[1],
    );
    const labels = {
      before: "До вспышки",
      fall: "Падение",
      pick: "Подхват",
      run: "Перевозка",
      dock: "Медотсек",
      return: "Возврат",
      end: "Четыре койки",
    };
    const fixed = [...gamma.matchAll(/add\('(before|fall|end)',(\d),(\d+)\)/g)];
    const transfers = [...gamma.matchAll(/add\('(pick|run|dock)',i,\[([\d,]+)\]\[i\]\)/g)];
    const back = gamma.match(/if\(i===(\d)\)add\('return',i,(\d+)\)/);
    const fps = Number(gamma.match(/const fps=(\d+)/)?.[1]);
    const plan = fixed.filter((m) => m[1] !== "end").map((m) => m.slice(1));
    for (let i = 0; i < people.length; i++) {
      if (back && Number(back[1]) === i) plan.push(["return", i, back[2]]);
      for (const [, kind, counts] of transfers) plan.push([kind, i, counts.split(",")[i]]);
    }
    plan.push(...fixed.filter((m) => m[1] === "end").map((m) => m.slice(1)));
    let start = 0;
    if (
      !fps ||
      !people.length ||
      fixed.length !== 2 * people.length + 1 ||
      transfers.length !== 3 ||
      plan.some(([, i, count]) => !people[i] || !Number(count))
    )
      warnings.push(gammaPath);
    else
      for (const [index, [kind, person, count]] of plan.entries()) {
        const id = "G" + String(index + 1).padStart(2, "0");
        const title = labels[kind] + (["return", "end"].includes(kind) ? "" : " · " + people[person]);
        const row = shot("Гамма · базовый монтаж", id, title);
        row.nodes.push({
          stage: "draft",
          label: count + " к · " + fps + " fps",
          path: gammaPath,
          start,
          length: Number(count),
        });
        start += Number(count);
        const dir = "renders/gamma/" + id;
        await asset(row, "detail", "Первый кадр", dir + "/start.png");
        await jobs(row, dir, /^detail[\w-]*\.json$/, "detail");
        await jobs(row, dir, /^take[\w-]*\.json$/);
      }
  }

  // Read the same order as the edit without importing project scripts.
  const source = await read("film/draft/cut.py");
  const order = source?.match(/^SHOTS\s*=\s*["']([\da-z ]+)["']\.split\(\)/m)?.[1];
  if (source && !order) warnings.push("film/draft/cut.py · SHOTS");
  for (const id of order?.trim().split(/\s+/) ?? []) {
    const folder = "renders/draft/frames/" + id;
    const notes = folder + "/notes.json";
    const meta = (await exists(notes)) ? await json(notes) : null;
    const row = shot("Два удара", id.toUpperCase(), meta?.title ?? "");
    await asset(row, "draft", "Blender", "renders/draft/scenes/" + id + ".blend");
    await frames(
      row,
      "draft",
      "Аниматик",
      folder,
      Number.isFinite(meta?.fps) && meta.fps > 0 ? meta.fps : 12,
      meta?.frames?.length,
    );
    const variants = { "2b": ["jump", "tracking"], "2c": ["galley"] };
    for (const take of variants[id] ?? []) {
      const name = "Mara-" + take + ".blend";
      const published = "models/performance/" + name;
      await asset(
        row,
        "detail",
        take,
        (await exists(published)) ? published : "renders/performance/" + take + "/" + name,
      );
      const dir = "renders/performance/" + take + "/frames";
      await frames(row, "animation", take, dir, 24, take === "galley" ? 216 : 144);
    }
    if (id === "2b") await jobs(row, "renders/restyle", /^Orion-ascent-[\w-]+\.json$/);
    if (id === "3e") await asset(row, "edit", "06B", "references/Orion-berth.mp4");
  }
  for (const id of (await files("renders/berth")).filter((n) => /^\d\d$/.test(n))) {
    const row = shot("Сборка 06B", "06B·" + id, "Сборка");
    const dir = "renders/berth/" + id;
    await asset(row, "detail", "Первый кадр", dir + "/start.png");
    await jobs(row, dir, /^(take\d+|kling\d+)\.json$/);
  }
  for (const take of ["yard", "tanks", "weld"]) {
    const row = shot("Сборка", take, "Орбита");
    const stem = "Orion-" + take;
    await asset(row, "draft", "Blender", `renders/assembly/${take}/${stem}.blend`);
    await asset(row, "detail", "Рендер", `renders/assembly/${stem}.mp4`);
    await jobs(row, "renders/restyle", new RegExp(`^${stem}-[a-z0-9-]+\\.json$`));
  }
  const refs = shot("Сборка", "refs", "Баки по референсам");
  await jobs(refs, "renders/restyle", /^tanks-refs-[0-9-]+\.json$/);
  const sun = shot("Сборка", "sun", "Против солнца");
  await asset(sun, "draft", "Blender", "renders/sun/Orion-sun.blend");
  await asset(sun, "detail", "Свет", "renders/sun/Orion-sun-photo.png");
  await jobs(sun, "renders/sun", /^Orion-sun-[\w-]+\.json$/);
  const rigger = shot("Сборка", "rigger", "Монтажник");
  await asset(rigger, "draft", "Рендер", "references/Orion-rigger.png");
  await asset(rigger, "detail", "Портрет", "references/Orion-rigger-photo.png");
  await jobs(rigger, "renders/restyle/rigger", /^[\w-]+\.json$/);
  const lunar = shot("Луна", "lunar", "Пролёт");
  await asset(lunar, "draft", "Рендер", "renders/lunar/base.png");
  await jobs(lunar, "renders/lunar", /^nano\.json$/, "detail");
  await jobs(lunar, "renders/lunar", /^kling\.json$/);
  const zenith = shot("Луна", "zenith", "Телескоп");
  await asset(zenith, "draft", "Blender", "renders/lunar/zenith/Orion-zenith-daylight.blend");
  await jobs(zenith, "renders/lunar", /^zenith-kling\.json$/);
  const voyage = "Orion · 3D";
  const master = shot(voyage, "V00", "Full Cut");
  await asset(master, "edit", "Film · 6", "references/Orion-voyage-v6.mp4");
  await asset(master, "edit", "Outbound", "references/Orion-outbound.mp4");
  await asset(master, "edit", "Lunar Flyby", "references/Orion-lunar-v6.mp4");
  await asset(master, "edit", "Film · 5", "references/Orion-voyage-v5.mp4");
  await asset(master, "edit", "Five Minutes to the Med Bay", "references/Orion-incident-v5.mp4");
  await asset(master, "edit", "Film · 4", "references/Orion-voyage-v4.mp4");
  await asset(master, "edit", "Med Bay · 4", "references/Orion-incident-v4.mp4");
  await asset(master, "edit", "Film · 3", "references/Orion-voyage-v3.mp4");
  await asset(master, "edit", "Med Bay · 3", "references/Orion-incident.mp4");
  await asset(master, "edit", "Film · 2", "references/Orion-voyage-v2.mp4");
  await asset(master, "edit", "First Cut", "references/Orion-voyage.mp4");
  for (const [id, title, scene, takes] of [
    ["V01", "Shield", ["bolt", "wave"], ["shield", "bolt", "wave"]],
    ["V02", "Assembly and Refueling", ["clamp", "valve"], ["clamp", "weld", "pair", "valve", "fleet"]],
    ["V03", "Lunar Flyby", ["pass"], ["surface", "scope", "pass"]],
    ["V04", "Deck Tour", [], ["burn", "optics", "climb", "gym", "ward", "mess", "lake", "memory", "ladder", "glasses"]],
    ["V05", "Gamma-Ray Burst", [], [
      "dose", "power", "order", "react", "lower", "brace", "run", "pause", "dizzy",
      "ilya", "spoon", "stumble", "mara", "rungs", "entry", "reach", "call", "floor",
    ]],
    ["V06", "Med Bay", [], ["backup", "lift", "haul", "cot", "refuge", "drip", "therapy", "wake", "iris"]],
    ["V07", "Engine Cutoff", ["depart"], ["stern", "console", "depart"]],
  ]) {
    const row = shot(voyage, id, title);
    for (const lens of scene) {
      const version = lens === "pass" && await exists("renders/voyage6/pass.blend") ? 6 : 4;
      await asset(row, "draft", "Blender · " + lens, `renders/voyage${version}/${lens}.blend`);
    }
    if (id === "V02") await asset(row, "draft", "Starship", "renders/voyage2/transfer.blend");
    if (id === "V03") await asset(row, "draft", "Station", "renders/voyage2/station.blend");
    for (const take of takes) {
      const wide = `renders/voyage6/${take}.mp4`;
      const path = id === "V03" && await exists(wide) ? wide : `renders/voyage5/reels/${take}.mp4`;
      await asset(row, "animation", take, path);
    }
    if (id === "V03" && await exists("film/outbound/cuts.json")) {
      const cuts = await json("film/outbound/cuts.json");
      let section;
      let index = 0;
      for (const entry of Array.isArray(cuts) ? cuts : []) {
        if (!Array.isArray(entry) || !/^[a-z0-9_]+$/.test(entry[0])) continue;
        const [take, , , title] = entry;
        if (title) section = shot(voyage, "V03" + String.fromCharCode(65 + index++), title);
        if (section) await asset(section, "animation", take, `renders/voyage6/reels/${take}.mp4`);
      }
    }
  }
  return { shots: shots.filter((s) => s.group === "Два удара" || s.nodes.length), warnings };
}

let media = new Map();
async function facts() {
  const data = await scan();
  if (playerOnly) {
    // Keep the shipped shot separate from the current local Blender file.
    // Opening the player never starts Blender automatically.
    if (await exists(bundledShot)) {
      let shot = data.shots.find((s) => s.id === "1B");
      if (!shot) {
        shot = { group: "Два удара", id: "1B", nodes: [] };
        data.shots.unshift(shot);
      }
      shot.title ||= "Транспортировка";
      shot.nodes.unshift({ stage: "draft", label: "Встроенная сцена", path: bundledShot, bundled: true });
    }
    for (const shot of data.shots)
      shot.nodes = shot.nodes.filter((n) => n.bundled || n.frames || /\.(mp4|png|blend)$/.test(n.path));
    data.shots = data.shots.filter((s) => s.nodes.length);
  }
  media = new Map(
    data.shots
      .flatMap((s) => s.nodes)
      .filter((n) => n.bundled || n.frames || /\.(mp4|png|blend)$/.test(n.path))
      .map((n) => [n.path, n]),
  );
  return data;
}

// One strip per request. No audio, no temporary files, no caller-supplied FFmpeg options.
async function preview({ path, start = 0 }) {
  const node = media.get(path);
  const full = node && (node.frames || /\.(mp4|png)$/.test(path)) && (await local(path));
  if (!full || !Number.isInteger(start) || start < 0 || start > 10000) throw Error("Нет такого кадра");
  const movie = path.endsWith(".mp4");
  const fps = node.fps ?? (movie ? 12 : 1);
  let frames = node.frames ?? 1;
  const options = { env, timeout: 8000, maxBuffer: 600000, encoding: "buffer" };
  const input = ["-protocol_whitelist", "file", "-f", movie ? "mov" : "image2"];
  if (movie) {
    if (!node.duration) {
      const probe = await run(
        "ffprobe",
        ["-v", "error", ...input, "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", full],
        options,
      );
      node.duration = Number(probe.stdout.toString());
    }
    frames = Math.max(1, Math.floor(node.duration * fps));
    input.push("-ss", String(start / fps));
  }
  if (!Number.isFinite(frames) || start >= frames) throw Error("Кадр вне диапазона");
  const count = Math.min(6, frames - start);
  let file = full;
  if (node.frames) {
    // Limit image2 to a verified contiguous set of frames.
    for (let i = 1; i <= count; i++) {
      if (!(await exists(path + "/" + String(start + i).padStart(4, "0") + ".png")))
        throw Error("Пропуск в последовательности кадров");
    }
    input.push("-framerate", String(fps), "-start_number", String(start + 1), "-start_number_range", "1");
    file += "/%04d.png";
  }
  const filters = [movie && "fps=12", "scale=384:-2", "tile=" + count + "x1"].filter(Boolean);
  const { stdout } = await run(
    "ffmpeg",
    [
      "-nostdin",
      "-v",
      "error",
      ...input,
      "-i",
      file,
      "-an",
      "-sn",
      "-vf",
      filters.join(","),
      "-frames:v",
      "1",
      "-q:v",
      "8",
      "-f",
      "mjpeg",
      "pipe:1",
    ],
    options,
  );
  if (!stdout.length) throw Error("Нет изображения");
  return { start, count, frames, fps, jpeg: stdout.toString("base64") };
}

// The viewer requests the GLB only when a user selects a .blend. Keep a single
// compressed result in RAM and split the transfer to fit the Air message limit.
const chunkSize = 192 * 1024;
const exporter = fileURLToPath(new URL("export_scene.py", import.meta.url));
let currentExport;
async function exportScene(full) {
  const blender =
    process.platform === "darwin" && existsSync("/Applications/Blender.app/Contents/MacOS/Blender")
      ? "/Applications/Blender.app/Contents/MacOS/Blender"
      : "blender";
  const dir = await mkdtemp(join(tmpdir(), "orion-view-"));
  try {
    await run(
      blender,
      [
        "--background",
        "--factory-startup",
        "--disable-autoexec",
        "--offline-mode",
        full,
        "--python-exit-code",
        "1",
        "--python",
        exporter,
        "--",
        dir,
      ],
      { env, timeout: 180000, maxBuffer: 16 * 1024 * 1024 },
    );
    const file = join(dir, "scene.glb");
    if ((await stat(file)).size > 128 * 1024 * 1024)
      throw Error("GLB больше 128 МБ. Используйте облегчённую сцену.");
    const json = await readFile(join(dir, "scene.json"));
    const header = Buffer.alloc(4);
    header.writeUInt32LE(json.length);
    return await promisify(gzip)(Buffer.concat([header, json, await readFile(file)]), { level: 2 });
  } catch (e) {
    if (e.code === "ENOENT") throw Error("Для 3D установите Blender 5.2 или добавьте blender в PATH.");
    if (e.killed) throw Error("Blender не завершил экспорт за 3 минуты.");
    if (e.cmd) throw Error("Blender не смог экспортировать сцену. Проверьте версию Blender и связанные файлы.");
    throw e;
  } finally {
    await rm(dir, { recursive: true, force: true });
  }
}
async function sceneChunk({ path, index = 0 }) {
  if (
    typeof path !== "string" ||
    !(path.endsWith(".blend") || media.get(path)?.bundled) ||
    !media.has(path) ||
    !Number.isInteger(index) ||
    index < 0
  )
    throw Error("Неизвестная сцена");
  const full = await local(path);
  if (!full) throw Error("Сцена недоступна");
  if (media.get(path).bundled) return chunk(await readFile(full), index);
  const stamp = (await stat(full)).mtimeMs;
  if (currentExport?.full !== full || currentExport.stamp !== stamp) {
    if (index) throw Error("Сцена изменилась. Откройте её ещё раз.");
    if (currentExport?.running) return { loading: true };
    const job = (currentExport = { full, stamp, running: true });
    exportScene(full)
      .then(
        (bytes) => {
          job.bytes = bytes;
        },
        (error) => {
          job.error = error;
        },
      )
      .finally(() => {
        job.running = false;
      });
  }
  if (currentExport.running) return { loading: true };
  if (currentExport.error) {
    const error = currentExport.error;
    currentExport = null;
    throw error;
  }
  return chunk(currentExport.bytes, index);
}

function chunk(bytes, index) {
  const count = Math.ceil(bytes.length / chunkSize);
  if (index >= count) throw Error("Нет такого блока сцены");
  return { count, chunk: bytes.subarray(index * chunkSize, (index + 1) * chunkSize).toString("base64") };
}

async function viewSource() {
  const [html, three, player] = await Promise.all(
    ["page.html", "vendor/three.min.js", "player.js"].map((file) =>
      readFile(new URL(file, import.meta.url), "utf8"),
    ),
  );
  return html
    .replace("/* VIEWPORT */", () => three + "\n" + player)
    .replace('data-app="orion-pipeline"', `data-app="${appId}"`)
    .replace("<title>Orion Pipeline</title>", `<title>${title}</title>`);
}

function tool(name, description, ui, properties = {}) {
  return {
    name,
    description,
    annotations: { readOnlyHint: true, destructiveHint: false },
    inputSchema: { type: "object", properties, additionalProperties: false },
    _meta: { ui },
  };
}
const tools = [
  tool("show", playerOnly ? "Открыть плеер Orion" : "Граф сцен Orion", { resourceUri: page }),
  tool(
    "scene",
    "Экспортировать локальную сцену Blender для 3D-просмотра",
    { visibility: ["app"] },
    { path: { type: "string" }, index: { type: "integer" } },
  ),
  tool("facts", playerOnly ? "Доступные сцены и рендеры" : "Планы, рендеры и локальные записи заданий", {}),
  tool(
    "preview",
    "Кадры выбранного рендера",
    { visibility: ["app"] },
    { path: { type: "string" }, start: { type: "integer" } },
  ),
];
async function answer(method, params) {
  switch (method) {
    case "initialize":
      return {
        protocolVersion: params.protocolVersion ?? "2025-06-18",
        serverInfo: { name: appId, version: "1" },
        instructions: playerOnly
          ? "Use show to open the player and facts for available scenes."
          : "Use show for the shot graph and facts for local production status.",
        capabilities: {
          tools: {},
          resources: {},
          ...(params.capabilities?.experimental?.["x-air-app"] !== undefined
            ? { experimental: { "x-air-app": { version: "1.0.0" } } }
            : {}),
        },
      };
    case "ping":
      return {};
    case "tools/list":
      return { tools };
    case "resources/list":
      return { resources: [{ name: title, uri: page, mimeType }] };
    case "resources/read":
      if (params.uri !== page) throw { code: -32602, message: "Unknown resource" };
      return {
        contents: [{ uri: page, mimeType, text: await viewSource() }],
      };
    case "tools/call": {
      if (!tools.some((t) => t.name === params.name)) throw { code: -32602, message: "Unknown tool" };
      try {
        const args = params.arguments ?? {};
        const data =
          params.name === "scene"
            ? await sceneChunk(args)
            : params.name === "preview"
              ? await preview(args)
              : await facts();
        return { content: [{ type: "text", text: JSON.stringify(data) }], structuredContent: data };
      } catch (e) {
        const reason = e.code === "ENOENT" ? "Нужны ffmpeg и ffprobe" : e.message.split("\n")[0];
        return { isError: true, content: [{ type: "text", text: reason }] };
      }
    }
    default:
      throw { code: -32601, message: "Unknown method" };
  }
}

const send = (data) => process.stdout.write(JSON.stringify({ jsonrpc: "2.0", ...data }) + "\n");
for await (const line of createInterface({ input: process.stdin })) {
  let message;
  try {
    message = JSON.parse(line);
    if (message.id !== undefined && message.method)
      send({ id: message.id, result: await answer(message.method, message.params ?? {}) });
  } catch (e) {
    send({ id: message?.id ?? null, error: { code: message ? (e.code ?? -32603) : -32700, message: e.message } });
  }
}
