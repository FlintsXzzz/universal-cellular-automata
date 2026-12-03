const { spawn } = require("child_process");
const WebSocket = require("ws");
const { execSync } = require("child_process");
const fs = require("fs");

const CHROME = "/home/hype/.agent-browser/browsers/chrome-155.0.8059.84/chrome";
const PROFILE = "/tmp/opencode/chrome-profile2";
try { execSync(`rm -rf ${PROFILE}`); } catch (e) {}

const proc = spawn(CHROME, [
  "--headless=new",
  "--remote-debugging-port=9222",
  `--user-data-dir=${PROFILE}`,
  "--no-sandbox",
  "--disable-gpu",
  "--window-size=1024,600",
  "http://localhost:5173",
], { stdio: ["ignore", "pipe", "pipe"] });

let chromeDied = false;
proc.on("exit", () => { chromeDied = true; });

function cdp(ws) {
  return (method, params) => new Promise((resolve, reject) => {
    const id = Date.now();
    let done = false;
    const timeout = setTimeout(() => {
      if (done) return;
      done = true;
      ws.removeListener("message", handler);
      reject(new Error("timeout " + method));
    }, 15000);
    const handler = (msg) => {
      let d;
      try { d = JSON.parse(msg.toString()); } catch (e) { return; }
      if (!d || d.id !== id) return;
      clearTimeout(timeout);
      done = true;
      ws.removeListener("message", handler);
      if (d.error) reject(new Error(method + ": " + JSON.stringify(d.error)));
      else resolve(d.result);
    };
    ws.on("message", handler);
    ws.send(JSON.stringify({ id, method, params }));
  });
}

function waitMs(ms) { return new Promise((r) => setTimeout(r, ms)); }

async function main() {
  await waitMs(2500);
  const targets = await fetch("http://localhost:9222/json").then(r => r.json());
  const page = targets.find(t => t.type === "page" && t.url.includes("5173"));
  if (!page) throw new Error("no page target: " + JSON.stringify(targets.map(t => ({title: t.title, type: t.type, url: t.url}))));
  console.log("Connected to page:", page.title);
  const c = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((res, rej) => { c.once("open", res); c.once("error", rej); });
  c.on("message", (m) => { console.log("RAW:", m.toString().slice(0, 200)); });
  const send = cdp(c);
  await waitMs(800);

  await send("Page.enable", {});
  await send("Runtime.enable", {});
  await send("Input.enable", {});
  console.log("CDP domains enabled");

  // Wait for load
  await new Promise((res) => {
    const handler = (msg) => {
      let d;
      try { d = JSON.parse(msg.toString()); } catch { return; }
      if (d.method === "Page.lifecycleEvent" && d.params.name === "load") {
        c.removeListener("message", handler);
        res();
      }
    };
    c.on("message", handler);
    setTimeout(() => { c.removeListener("message", handler); res(); }, 8000);
  });
  await waitMs(1500); // let canvas paint
  console.log("Page loaded");

  function screenshot(name, w, h) {
    return send("Page.setDeviceMetricsOverride", { width: w, height: h, deviceScaleFactor: 1, mobile: false })
      .then(() => waitMs(700))
      .then(() => send("Page.captureScreenshot", { format: "png" }))
      .then((res) => {
        fs.writeFileSync(`/tmp/opencode/${name}`, Buffer.from(res.data, "base64"));
        console.log("wrote /tmp/opencode/" + name);
      });
  }

  await screenshot("shot1_1024x600.png", 1024, 600);

  // click centre of canvas to select a cell
  const pt = await send("Runtime.evaluate", {
    expression: `( () => { const c = document.querySelector('canvas'); const r = c.getBoundingClientRect(); return {x: r.left + r.width/2, y: r.top + r.height/2}; } )()`,
    returnByValue: true,
  });
  const p2 = pt.result.value;
  console.log("click at", p2);
  await send("Input.dispatchMouseEvent", { type: "mouseMoved", x: p2.x, y: p2.y });
  await send("Input.dispatchMouseEvent", { type: "mousePressed", x: p2.x, y: p2.y, button: "left", clickCount: 1 });
  await send("Input.dispatchMouseEvent", { type: "mouseReleased", x: p2.x, y: p2.y, button: "left", clickCount: 1 });
  await waitMs(500);

  // step forward with 's'
  await send("Input.dispatchKeyEvent", { type: "keyDown", key: "s" });
  await send("Input.dispatchKeyEvent", { type: "keyUp", key: "s" });
  await waitMs(600);

  await screenshot("shot2_1024x600_after_step.png", 1024, 600);

  // portrait
  await screenshot("shot3_390x844.png", 390, 844);

  c.close();
  try { proc.kill(); } catch (e) {}
  console.log("DONE");
}

main().then(() => process.exit(0)).catch((e) => { console.error("ERR", e); try { proc.kill(); } catch {}; process.exit(1); });
