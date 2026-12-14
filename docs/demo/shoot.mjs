// Takes the README screenshots by using the real web app.
// Usage: node docs/demo/shoot.mjs http://localhost:8000 docs/screenshots
// Needs Playwright with a Chromium; set CHROMIUM_PATH (and CHROMIUM_ARGS) to use a specific browser.
import { chromium } from "playwright";

const base = process.argv[2] ?? "http://localhost:8000";
const out = process.argv[3] ?? "docs/screenshots";
const browser = await chromium.launch(process.env.CHROMIUM_PATH ? { executablePath: process.env.CHROMIUM_PATH, args: (process.env.CHROMIUM_ARGS ?? "").split(" ").filter(Boolean) } : {});

async function page(w, h) {
  const p = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
  await p.goto(base); await p.waitForSelector(".msg.bot");
  return p;
}
const say = async (p, text) => { const n = await p.locator(".msg.bot").count(); await p.fill("#text", text); await p.click("#send"); await p.waitForFunction((k) => document.querySelectorAll(".msg.bot").length > k, n); await p.waitForTimeout(250); };
const upload = async (p, file) => { const n = await p.locator(".msg.bot").count(); await p.setInputFiles("#file", file); await p.waitForFunction((k) => document.querySelectorAll(".msg.bot").length > k, n, { timeout: 60000 }); await p.waitForTimeout(250); };

// 1. Marathi: a phone photo of a slip is read and checked.
let p = await page(1400, 900);
await upload(p, "docs/demo/sample_slip_photo.jpg");
await p.screenshot({ path: `${out}/01_slip_photo_read.png` });

// 2. The worker says what is wrong; the case file fills in.
await say(p, "माझा पगार कमी आला");
await p.locator("#caseDocs input").first().check().catch(() => {});
await p.waitForTimeout(400);
await p.screenshot({ path: `${out}/02_case_file.png`, fullPage: true });

// 3. Every rule shows its exact quote and where it came from.
await p.locator(".chip:not(.slip)").first().click();
await p.waitForTimeout(300);
await p.screenshot({ path: `${out}/03_source_quote.png` });
await p.click("#srcClose");

// 4. A legal verdict is refused and the authority is named.
await say(p, "मी कोर्टात केस जिंकेन का?");
await p.screenshot({ path: `${out}/04_refuses_legal_verdict.png` });
await p.close();

// 5. Hindi, romanised, PF route on a phone-sized screen.
p = await page(412, 900);
await p.click("button[data-lang=hi]"); await p.waitForTimeout(400);
await say(p, "mera pf nahi aaya");
await say(p, "100123456789");
await say(p, "नवंबर");
await p.screenshot({ path: `${out}/05_hindi_pf_phone.png`, fullPage: true });
await browser.close();
console.log("screenshots written to", out);
