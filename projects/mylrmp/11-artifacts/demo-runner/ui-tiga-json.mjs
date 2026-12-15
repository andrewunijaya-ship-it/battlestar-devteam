// Captures the ADMIN sidebar of the menu-variant branches (a, b, c, mega) and the 1440/390 screenshots.
// Writes branches.json next to the screenshots. Usage: node ui-tiga-json.mjs [--out=../lrmp-ui-tiga]
import { chromium } from 'playwright';
import { execSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const REPO = 'C:/Users/Admin/work/mylrmp2';
const BASE = 'http://127.0.0.1:8000';
const arg = (k, d = '') => (process.argv.find((a) => a.startsWith(`--${k}=`)) || '').split('=')[1] || d;
const OUT = path.resolve(arg('out', 'C:/Users/Admin/work/lrmp-ui-tiga'));
const VARIANTS = [
  ['a', 'andrew/admin-ui-a'],
  ['b', 'andrew/admin-ui-b'],
  ['c', 'andrew/admin-ui-c'],
  ['m', 'andrew/admin-ui-mega'],
];

// git lives in the Hermes tools folder on this machine; fall back to it when not on PATH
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

fs.mkdirSync(OUT, { recursive: true });
const result = {};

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

  const parent = page.locator('button.nav-parent').filter({ hasText: /Pentadbiran Sistem/ }).first();
  if ((await parent.getAttribute('aria-expanded')) !== 'true') await parent.click();
  await page.waitForTimeout(500);

  // the ADMIN group's own list: captions (nav-kumpulan) and links, in DOM order
  const struktur = await page.evaluate(() => {
    const lists = [...document.querySelectorAll('ul.nav-sub')].filter((u) => /Pengguna/.test(u.innerText));
    if (!lists.length) return { items: [], kumpulan: [] };
    const items = [];
    const kumpulan = [];
    for (const li of lists[0].querySelectorAll(':scope > li')) {
      if (li.classList.contains('nav-kumpulan')) {
        kumpulan.push(li.innerText.trim());
      } else {
        const a = li.querySelector('a');
        const label = a ? a.innerText.trim().replace(/\s+/g, ' ') : li.innerText.trim().replace(/\s+/g, ' ');
        items.push({ label, badge: !!li.querySelector('.nav-langkah'), peta: li.querySelector('.nav-peta')?.innerText.trim() || null });
      }
    }
    return { items, kumpulan };
  });

  await page.screenshot({ path: path.join(OUT, `${key}-1440.png`) });
  result[key] = { branch, ...struktur, jumlah: struktur.items.length, kumpulanBil: struktur.kumpulan.length };
  console.log(`variant ${key} (${branch}): ${struktur.items.length} items, ${struktur.kumpulan.length} captions | ${struktur.items.map((i) => i.label).join(' | ')}`);

  await page.setViewportSize({ width: 390, height: 844 });
  await page.waitForTimeout(500);
  await page.screenshot({ path: path.join(OUT, `${key}-390.png`) });
  await ctx.close();
}
await browser.close();
fs.writeFileSync(path.join(OUT, 'branches.json'), JSON.stringify(result, null, 2));
console.log('done ->', OUT);
