// Usage: node export_pptx.mjs <slide url> <out dir> <chrome debug port>
// Opens the open-slide page in headless Chrome and clicks Download > Export as PPTX.
// The menu item exists only in the browser, so a script has to drive it.
import { spawn } from "node:child_process";
import { existsSync, mkdtempSync, readdirSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";

const [url, outArg, portArg] = process.argv.slice(2);
const out = resolve(outArg); // Chrome stalls on a download path that holds `..`
const port = Number(portArg);
const chromePath = [
  process.env.CHROME,
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  "/usr/bin/google-chrome",
  "/usr/bin/chromium",
].find((p) => p && existsSync(p));
if (!chromePath)
  throw new Error("Chrome not found. Set CHROME to its executable.");
const profile = mkdtempSync(join(tmpdir(), "make-deck-chrome-"));
const chrome = spawn(
  chromePath,
  [
    "--headless=new",
    `--remote-debugging-port=${port}`,
    "--window-size=1600,900",
    `--user-data-dir=${profile}`,
    url,
  ],
  { stdio: "ignore" },
);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const stop = async () => {
  if (chrome.exitCode === null) {
    const exited = new Promise((r) => chrome.once("exit", r));
    chrome.kill();
    await exited; // Chrome writes to the profile until it exits
  }
  rmSync(profile, {
    recursive: true,
    force: true,
    maxRetries: 5,
    retryDelay: 200,
  });
};
process.on("uncaughtException", async (e) => {
  await stop();
  console.error(e);
  process.exit(1);
});

let targets;
for (let i = 0; i < 40 && !targets; i++) {
  await sleep(500); // Chrome needs a few seconds to start
  targets = await fetch(`http://127.0.0.1:${port}/json`)
    .then((r) => r.json())
    .catch(() => undefined);
}
if (!targets) throw new Error("Chrome did not open its debug port.");
const ws = new WebSocket(
  targets.find((t) => t.type === "page").webSocketDebuggerUrl,
);
await new Promise((r) => (ws.onopen = r));
let id = 0;
const pending = new Map();
ws.onmessage = (e) => {
  const m = JSON.parse(e.data);
  pending.get(m.id)?.(m);
};
const send = (method, params = {}) =>
  new Promise((r) => {
    const i = ++id;
    pending.set(i, r);
    ws.send(JSON.stringify({ id: i, method, params }));
  });
const ev = async (expr) =>
  (
    await send("Runtime.evaluate", {
      expression: expr,
      awaitPromise: true,
      returnByValue: true,
    })
  ).result?.result?.value;
const click = async (x, y) => {
  for (const type of ["mouseMoved", "mousePressed", "mouseReleased"])
    await send("Input.dispatchMouseEvent", {
      type,
      x,
      y,
      button: "left",
      clickCount: 1,
    });
};
const center = (selector) =>
  `(()=>{${selector};if(!el)return 'null';const b=el.getBoundingClientRect();return JSON.stringify([b.x+b.width/2,b.y+b.height/2])})()`;

await send("Browser.setDownloadBehavior", {
  behavior: "allow",
  downloadPath: out,
  eventsEnabled: true,
});
await sleep(2500);
const button = JSON.parse(
  await ev(
    center(
      `const el=[...document.querySelectorAll('button')].find(b=>b.getAttribute('aria-label')==='Download'||b.textContent.trim()==='Download')`,
    ),
  ),
);
if (!button)
  throw new Error("No Download button on the page. Is the slide URL right?");
await click(...button);
await sleep(800);
const item = JSON.parse(
  await ev(
    center(
      `const el=[...document.querySelectorAll('[role=menuitem]')].find(i=>i.textContent.trim()==='Export as PPTX')`,
    ),
  ),
);
if (!item)
  throw new Error(
    'No "Export as PPTX" menu item. Check the open-slide version.',
  );
const done = () => readdirSync(out).filter((f) => f.endsWith(".pptx"));
await click(...item);
for (let i = 0; i < 240 && done().length === 0; i++) await sleep(500);
await sleep(500);
ws.close();
await stop();
if (done().length === 0) throw new Error("The export produced no .pptx file.");
