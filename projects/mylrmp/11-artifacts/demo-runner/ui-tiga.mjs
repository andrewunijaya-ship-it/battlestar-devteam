// Screenshots the three ADMIN menu variants (A, B, C) against the local demo site.
// Usage: node ui-tiga.mjs [--out=../lrmp-ui-tiga]
import { chromium } from 'playwright';
import { execSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const REPO = 'C:/Users/Admin/work/mylrmp2';
const BASE = 'http://127.0.0.1:8000';
const arg = (k, d = '') => (process.argv.find((a) => a.startsWith(`--${k}=`)) || '').split('=')[1] || d;
const OUT = path.resolve(arg('out', 'C:/Users/Admin/work/lrmp-ui-tiga'));
const VARIANTS = [['a', 'andrew/admin-ui-a'], ['b', 'andrew/admin-ui-b'], ['c', 'andrew/admin-ui-c']];

fs.mkdirSync(OUT, { recursive: true });

// git may not be on PATH outside the Hermes shell: fall back to the portable tools folder.
const GIT = (() => {
  const cands = [process.env.GIT, 'git'];
  const tools = path.join(process.env.LOCALAPPDATA || '', 'hermes', 'tools');
  try {
    for (const d of fs.readdirSync(tools)) {
      if (d.startsWith('git-')) cands.push(path.join(tools, d, 'ucrt64', 'bin', 'git.exe'), path.join(tools, d, 'cmd', 'git.exe'));
    }
  } catch {}
  for (const c of cands) {
    if (!c) continue;
    try { execSync(`"${c}" --version`, { stdio: 'ignore' }); return c; } catch {}
  }
  return 'git';
})();

const browser = await chromium.launch({ channel: 'chrome', headless: true });
for (const [key, branch] of VARIANTS) {
  execSync(`"${GIT}" -C "${REPO}" checkout -q ${branch}`);
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 1000 } });
  const page = await ctx.newPage();
  await page.goto(`${BASE}/pegawai/login`, { waitUntil: 'networkidle' });
  await page.getByText(/Lihat Akaun Demo/i).first().click();
  await page.waitForTimeout(700);
  await page.locator('li,button,a').filter({ hasText: /admin@doa\.gov\.my/ }).first().click();
  await page.waitForTimeout(2500);
  await page.goto(`${BASE}/pegawai/modul/admin`, { waitUntil: 'networkidle' });
  await page.waitForTimeout(900);
  // open the ADMIN group in the sidebar so the whole menu is visible
  const parent = page.locator('button.nav-parent').filter({ hasText: /Pentadbiran Sistem/ }).first();
  if ((await parent.getAttribute('aria-expanded')) !== 'true') await parent.click();
  await page.waitForTimeout(500);
  await page.screenshot({ path: path.join(OUT, `${key}-1440.png`) });
  const items = await page.$$eval('ul.nav-sub li', (els) => els.map((e) => e.innerText.trim().replace(/\s+/g, ' ')).filter(Boolean));
  console.log(`variant ${key} (${branch}) sidebar: ${items.join(' | ')}`);
  await page.setViewportSize({ width: 390, height: 844 });
  await page.waitForTimeout(500);
  await page.screenshot({ path: path.join(OUT, `${key}-390.png`) });
  await ctx.close();
}
await browser.close();
console.log('done ->', OUT);
