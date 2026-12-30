// Generate cover screenshots (covers/<slug>.zh.png and .en.png) for every
// note in notes.json, using the browser locale to pick the language.
// Usage: node scripts/covers.mjs [slug ...]   (needs `playwright` installed)
import { readFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
let playwright;
try { playwright = require('playwright'); }
catch {
  const { execSync } = await import('node:child_process');
  const globalRoot = execSync('npm root -g').toString().trim();
  playwright = require(join(globalRoot, 'playwright'));
}

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const manifest = JSON.parse(readFileSync(join(root, 'notes.json'), 'utf8'));
const only = process.argv.slice(2);
const slugs = manifest.notes.map(r => r.slug).filter(s => !only.length || only.includes(s));
mkdirSync(join(root, 'covers'), { recursive: true });

const browser = await playwright.chromium.launch();
for (const slug of slugs) {
  for (const [lang, locale] of [['zh', 'zh-CN'], ['en', 'en-US']]) {
    const context = await browser.newContext({ locale, viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 });
    const page = await context.newPage();
    await page.goto(pathToFileURL(join(root, 'notes', slug, 'index.html')).href, { waitUntil: 'load' });
    await page.waitForTimeout(400);
    // Some notes ignore the browser locale; click their language button if needed.
    const current = await page.evaluate(() => document.documentElement.lang.toLowerCase().split('-')[0]);
    if (current !== lang) {
      const btn = page.locator(`button[lang^="${lang}"], button[data-lang^="${lang}"]`).first();
      if (await btn.count()) await btn.click();
    }
    await page.waitForTimeout(400);
    const out = join(root, 'covers', `${slug}.${lang}.png`);
    await page.screenshot({ path: out });
    console.log('wrote', out);
    await context.close();
  }
}
await browser.close();
