import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";

const BUILD_DIR = path.resolve(
  "d:/存储/课程资料/测控电路/806B测控电路_2018-2026整理/AI分析/gemini/build"
);
const HTML_PATH = path.join(BUILD_DIR, "report.html");
const RAW_PDF_PATH = path.join(BUILD_DIR, "report_raw.pdf");
const CHROME_TMP = path.join(BUILD_DIR, "chrome_tmp");
const CHROME_EXE = "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe";

fs.rmSync(CHROME_TMP, { recursive: true, force: true });
fs.mkdirSync(CHROME_TMP, { recursive: true });

const chrome = spawn(
  CHROME_EXE,
  [
    "--headless=new",
    "--disable-gpu",
    "--no-sandbox",
    "--disable-dev-shm-usage",
    "--allow-file-access-from-files",
    "--remote-debugging-port=0",
    `--user-data-dir=${CHROME_TMP}`,
    "about:blank",
  ],
  { stdio: ["ignore", "pipe", "pipe"] }
);

function waitForPort() {
  return new Promise((resolve, reject) => {
    let stderrBuf = "";
    const timer = setTimeout(() => reject(new Error("Chrome startup timeout: " + stderrBuf)), 15000);
    chrome.stderr.on("data", (chunk) => {
      stderrBuf += chunk.toString("utf-8");
      const m = stderrBuf.match(/DevTools listening on ws:\/\/127\.0\.0\.1:(\d+)\//);
      if (m) {
        clearTimeout(timer);
        resolve(Number(m[1]));
      }
    });
    chrome.on("exit", (code) => {
      clearTimeout(timer);
      reject(new Error(`Chrome exited early (${code}): ${stderrBuf}`));
    });
  });
}

class CDPClient {
  constructor(wsUrl) {
    this.ws = new WebSocket(wsUrl);
    this.nextId = 1;
    this.pending = new Map();
    this.listeners = new Map();
  }
  async connect() {
    await new Promise((resolve, reject) => {
      this.ws.addEventListener("open", resolve, { once: true });
      this.ws.addEventListener("error", reject, { once: true });
    });
    this.ws.addEventListener("message", (evt) => {
      const msg = JSON.parse(evt.data);
      if (msg.id) {
        const p = this.pending.get(msg.id);
        if (p) {
          this.pending.delete(msg.id);
          if (msg.error) p.reject(new Error(JSON.stringify(msg.error)));
          else p.resolve(msg.result);
        }
      } else if (msg.method) {
        const list = this.listeners.get(msg.method) || [];
        for (const fn of list) fn(msg.params);
      }
    });
  }
  send(method, params = {}) {
    const id = this.nextId++;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }
  waitFor(method, timeoutMs = 30000) {
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => reject(new Error(`Timeout waiting for ${method}`)), timeoutMs);
      const handler = (params) => {
        clearTimeout(timer);
        const list = this.listeners.get(method) || [];
        this.listeners.set(method, list.filter((x) => x !== handler));
        resolve(params);
      };
      const list = this.listeners.get(method) || [];
      list.push(handler);
      this.listeners.set(method, list);
    });
  }
  close() {
    try { this.ws.close(); } catch {}
  }
}

try {
  const port = await waitForPort();
  const res = await fetch(`http://127.0.0.1:${port}/json/list`);
  const targets = await res.json();
  const pageTarget = targets.find((t) => t.type === "page");
  if (!pageTarget) throw new Error("No page target found");

  const cdp = new CDPClient(pageTarget.webSocketDebuggerUrl);
  await cdp.connect();
  await cdp.send("Page.enable");
  await cdp.send("Runtime.enable");

  const loadPromise = cdp.waitFor("Page.loadEventFired", 45000);
  await cdp.send("Page.navigate", { url: pathToFileURL(HTML_PATH).href });
  await loadPromise;

  const checkRes = await cdp.send("Runtime.evaluate", {
    awaitPromise: true,
    returnByValue: true,
    expression: `(async () => {
      await document.fonts.ready;
      const imgs = Array.from(document.querySelectorAll('img'));
      await Promise.all(imgs.map(img => img.complete ? Promise.resolve() : new Promise(r => { img.onload = r; img.onerror = r; })));
      const broken = imgs.filter(img => !img.complete || img.naturalWidth === 0).map(i => i.src);
      const links = document.querySelectorAll('a[href^="#"]').length;
      const ids = new Set(Array.from(document.querySelectorAll('[id]')).map(e => e.id));
      const brokenAnchors = Array.from(document.querySelectorAll('a[href^="#"]'))
        .map(a => a.getAttribute('href').slice(1))
        .filter(h => !ids.has(h));
      return {
        images_total: imgs.length,
        broken_images: broken.length,
        broken_list: broken.slice(0, 5),
        links_total: links,
        broken_anchors: brokenAnchors.length,
        broken_anchor_list: brokenAnchors.slice(0, 5),
      };
    })()`,
  });
  console.log("DOM pre-print check:", JSON.stringify(checkRes.result.value));
  const stats = checkRes.result.value;
  if (stats.images_total < 60 || stats.broken_images > 0 || stats.broken_anchors > 0) {
    throw new Error("Pre-print DOM assertion failed: " + JSON.stringify(stats));
  }

  const pdfRes = await cdp.send("Page.printToPDF", {
    printBackground: true,
    preferCSSPageSize: true,
    generateDocumentOutline: true,
    scale: 1,
    transferMode: "ReturnAsBase64",
  });

  const pdfBuf = Buffer.from(pdfRes.data, "base64");
  fs.writeFileSync(RAW_PDF_PATH, pdfBuf);
  console.log(`Printed ${RAW_PDF_PATH} (${(pdfBuf.length / 1024 / 1024).toFixed(2)} MB)`);
  cdp.close();
} finally {
  try { chrome.kill(); } catch {}
  setTimeout(() => {
    fs.rmSync(CHROME_TMP, { recursive: true, force: true });
  }, 500);
}
