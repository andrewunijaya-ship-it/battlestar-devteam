/**
 * MyLRMP — scripted walkthrough of the local demo site.
 *
 * It drives the real pages of http://127.0.0.1:8000 through one full application
 * (syarikat → pegawai → kuiri → jawapan), then opens records at the later stages that
 * already exist in the demo data, and ends on the audit trail of what it just did.
 *
 * Every screen carries a caption bar: Bahasa Melayu and English, or only one of them.
 *
 *   node demo-aliran.mjs                      both languages, 3.5 s per step
 *   node demo-aliran.mjs --lang=ms            Malay only
 *   node demo-aliran.mjs --lang=en --dwell=5000
 *   node demo-aliran.mjs --step               wait for Enter at each step (presenter mode)
 *   node demo-aliran.mjs --headless=true      no window (checks the script)
 *
 * It signs in through the demo account buttons on the sign-in pages; it never types a password.
 */
import { chromium } from 'playwright';
import readline from 'node:readline';
import fs from 'node:fs';
import path from 'node:path';

const flag = (name, def) => {
  const hit = process.argv.find((a) => a === `--${name}` || a.startsWith(`--${name}=`));
  if (!hit) return def;
  const [, v] = hit.split('=');
  return v === undefined ? true : v;
};

const BASE = String(flag('base', 'http://127.0.0.1:8000')).replace(/\/$/, '');
const LANG = String(flag('lang', 'both')); // both | ms | en | zh
const LANG_ZH = LANG === 'zh';
const DWELL = Number(flag('dwell', 3500));
const HEADLESS = flag('headless', false) === true || flag('headless', false) === 'true';
const STEP_MODE = flag('step', false) === true || flag('step', false) === 'true';
const SHOTS = flag('shots', ''); // folder for one screenshot per step, or '' for none
const PERANAN = String(flag('peranan', ''));  // show only this role's actions
const SERVIS = String(flag('servis', ''));    // show only this service's steps
const COMPANY = flag('company', ''); // demo company name; empty = pick one that still has a monthly quota

const rl = STEP_MODE ? readline.createInterface({ input: process.stdin, output: process.stdout }) : null;
const pause = () => new Promise((res) => (rl ? rl.question('   ⏎  teruskan / continue', () => res()) : res()));

const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const failures = [];
const ctx = {};
let stepNo = 0;
const steps = [];

const LOOK = [
  [
    "Portal industri berasingan daripada portal pegawai; akaun demo memendekkan jalan masuk.",
    "The industry portal is separate from the officer portal; demo accounts shorten the way in."
  ],
  [
    "Tiga soalan pada skrin pertama: siapa saya, apa perlu dibuat hari ini, apa yang menunggu.",
    "Three questions on the first screen: who am I, what is due today, what is waiting."
  ],
  [
    "Setiap baris menyebut peringkatnya; tiada butang tanpa makna.",
    "Every row names its stage; no button without a meaning."
  ],
  [
    "Saringan dahulu, Borang A kemudian — susunan ini datang dari SRS 01-01.",
    "Screening first, Borang A later — this order comes from SRS 01-01."
  ],
  [
    "Hasil semakan silang ditulis pada medan itu sendiri, bukan dalam e-mel berasingan.",
    "The cross-check result is written on the field itself, not in a separate e-mail."
  ],
  [
    "Rekod dicipta, nombor dijana, status «Dihantar» — semuanya dalam satu tindakan.",
    "A record is created, its number generated, status «Dihantar» — all in one action."
  ],
  [
    "Kerja datang kepada orang; pegawai tidak memburu kerja dalam senarai panjang.",
    "Work comes to the person; the officer does not hunt for work in a long list."
  ],
  [
    "Peti masuk memegang semua permohonan; tapisan peringkat mengikut peranan.",
    "The inbox holds every application; stage filters follow the role."
  ],
  [
    "Pemilik langkah semasa dinamakan, dan yang bukan pemilik diberitahu supaya tidak menunggu.",
    "The current step owner is named, and non-owners are told so they stop waiting."
  ],
  [
    "Butang tindakan muncul ikut peringkat dan kebenaran akaun — bukan ikut menu.",
    "Action buttons follow the stage and the account permission — not the menu."
  ],
  [
    "Ulasan wajib sebelum bertindak; setiap peralihan ditulis ke jejak audit.",
    "A remark is required before acting; every transition is written to the audit trail."
  ],
  [
    "Ketua Unit meluluskan nama; permohonan kembali kepada syarikat untuk Borang A.",
    "The unit head approves the name; the application returns to the company for Borang A."
  ],
  [
    "Hari berlalu dikira sistem, jadi SLA kelihatan tanpa perlu bertanya.",
    "Days elapsed are computed, so the SLA is visible without asking anyone."
  ],
  [
    "Kuiri terikat pada bab yang disemak, dan sebabnya wajib.",
    "The query is tied to the chapter under review, and its reason is mandatory."
  ],
  [
    "Status dan pemilik baharu berubah serentak — tiada keadaan separuh jalan.",
    "Status and the new owner change together — there is no half-way state."
  ],
  [
    "Lima hari bekerja, cuti hujung minggu tidak dikira; tarikh akhir tertera pada skrin.",
    "Five working days, weekends not counted; the deadline is printed on the screen."
  ],
  [
    "Jawapan berada di tempat soalan, pada bab yang sama dalam Borang A.",
    "The answer sits where the question is, on the same chapter of Borang A."
  ],
  [
    "Empat unit teknikal menilai dahulu; label disemak selepas itu.",
    "The four technical units assess first; the label is reviewed after that."
  ],
  [
    "Keputusan dibuat manusia; sistem hanya merekod siapa, bila dan atas dasar apa.",
    "People decide; the system only records who, when and on what basis."
  ],
  [
    "Empat puluh lapan jam selepas notifikasi kelulusan; lewat, permohonan terbatal.",
    "Forty-eight hours after the approval notice; late means the application lapses."
  ],
  [
    "Hasil akhir: sijil elektronik, label berkod QR, dan rekod yang boleh disemak orang awam.",
    "The end product: an electronic certificate, a QR-coded label, and a record the public can check."
  ],
  [
    "Invois dijana sistem, bukan ditaip pegawai; bayaran melalui e-Pay.",
    "Invoices are generated by the system, not typed by an officer; payment goes through e-Pay."
  ],
  [
    "Empat fakta pada setiap baris: siapa, apa, objek, bila — dan boleh dieksport.",
    "Four facts per row: who, what, object, when — and it exports."
  ]
];

const META = [
  {
    "zh": "公司从产业门户登录：演示账号一键进入，界面不动。",
    "zhLook": "产业门户和官员门户是两个门；演示账号把进门这一步缩短。",
    "peranan": [
      "Syarikat"
    ],
    "servis": "daftar",
    "pelaku": "Syarikat"
  },
  {
    "zh": "公司首页：今天要做什么、哪一单在等我。",
    "zhLook": "第一屏只回答三个问题：我是谁、今天做什么、什么在等我。",
    "peranan": [
      "Syarikat"
    ],
    "servis": "daftar",
    "pelaku": "Syarikat"
  },
  {
    "zh": "申请清单：21 条样本，状态一眼看清。",
    "zhLook": "每一行都写明所处阶段，不点进去也知道下一步。",
    "peranan": [
      "Syarikat"
    ],
    "servis": "daftar",
    "pelaku": "Syarikat"
  },
  {
    "zh": "新申请先从「初筛」开始：按 Isi data contoh 自动填样例。",
    "zhLook": "先筛后填表，这个顺序来自 SRS 01-01。",
    "peranan": [
      "Syarikat"
    ],
    "servis": "daftar",
    "pelaku": "Syarikat"
  },
  {
    "zh": "活性成分自动交叉核对（MyPesticide／Jadual Pertama）。",
    "zhLook": "核对结果直接写在字段上，不再靠邮件来回。",
    "peranan": [
      "Syarikat"
    ],
    "servis": "daftar",
    "pelaku": "Syarikat"
  },
  {
    "zh": "提交后系统建单并生成编号，状态变 Dihantar。",
    "zhLook": "建单、编号、状态三个动作合成一次提交。",
    "peranan": [
      "Syarikat"
    ],
    "servis": "daftar",
    "pelaku": "Syarikat"
  },
  {
    "zh": "换到官员端：Tugasan Saya 是「轮到你了」的清单。",
    "zhLook": "工作来找人，而不是人在长列表里找工作。",
    "peranan": [
      "Pegawai"
    ],
    "servis": "daftar",
    "pelaku": "Pegawai"
  },
  {
    "zh": "申请收件箱：63 条，按阶段标出下一步。",
    "zhLook": "收件箱放全部申请，阶段筛选跟着角色走。",
    "peranan": [
      "Pegawai"
    ],
    "servis": "daftar",
    "pelaku": "Pegawai"
  },
  {
    "zh": "打开刚提交的那一单：系统直接说「等谁」。",
    "zhLook": "当一步的负责人被点名，非负责人会被明确告知无需动作。",
    "peranan": [
      "Pegawai"
    ],
    "servis": "daftar",
    "pelaku": "Pegawai"
  },
  {
    "zh": "有权限的人才看到动作面板（名称审查）。",
    "zhLook": "动作按钮由「阶段＋权限」决定，不是菜单决定。",
    "peranan": [
      "Pegawai",
      "Pegawai Pelabelan"
    ],
    "servis": "daftar",
    "pelaku": "Pegawai Pelabelan"
  },
  {
    "zh": "填写意见（必填）后送回主管：状态自动前进。",
    "zhLook": "必填意见，且每次转段都写进审计。",
    "peranan": [
      "Pegawai",
      "Pegawai Pelabelan"
    ],
    "servis": "daftar",
    "pelaku": "Pegawai Pelabelan"
  },
  {
    "zh": "KU 批准名称：申请回到公司去填 Borang A。",
    "zhLook": "名称通过不是终点，下一步回到公司。",
    "peranan": [
      "Pegawai",
      "Ketua Unit Pelabelan"
    ],
    "servis": "daftar",
    "pelaku": "Ketua Unit Pelabelan"
  },
  {
    "zh": "样本单：技术评估阶段，页头给出已过天数与等待对象。",
    "zhLook": "天数由系统计算，SLA 不用问人。",
    "peranan": [
      "Pegawai",
      "Penilai Teknikal"
    ],
    "servis": "kuiri",
    "pelaku": "Penilai Teknikal"
  },
  {
    "zh": "发查询（kuiri）：必须写理由，且对应具体章节。",
    "zhLook": "查询绑定到被审查的章节，理由必填。",
    "peranan": [
      "Pegawai",
      "Penilai Teknikal"
    ],
    "servis": "kuiri",
    "pelaku": "Penilai Teknikal"
  },
  {
    "zh": "状态变成「等公司答复」，等待人从官员换成公司。",
    "zhLook": "状态和新的负责人同时切换，没有中间态。",
    "peranan": [
      "Pegawai"
    ],
    "servis": "kuiri",
    "pelaku": "Pegawai"
  },
  {
    "zh": "公司看到答复倒计时：5 个工作日，到 21 Disember 2026。",
    "zhLook": "按工作日算，周末不计；截止日直接印在屏幕上。",
    "peranan": [
      "Syarikat"
    ],
    "servis": "kuiri",
    "pelaku": "Syarikat"
  },
  {
    "zh": "Borang A 里，查询原文出现在相应章节，就地作答。",
    "zhLook": "答案就在问题旁边，同一屏完成。",
    "peranan": [
      "Syarikat"
    ],
    "servis": "kuiri",
    "pelaku": "Syarikat"
  },
  {
    "zh": "标签审核阶段：四个技术单元通过后才轮到标签。",
    "zhLook": "先四个技术单元，再标签审核。",
    "peranan": [
      "Pegawai",
      "Ketua Unit Pelabelan"
    ],
    "servis": "label",
    "pelaku": "Ketua Unit Pelabelan"
  },
  {
    "zh": "董事会决策阶段：人做决定，系统只记录依据。",
    "zhLook": "决定由人做；系统记录谁、何时、凭什么。",
    "peranan": [
      "Pegawai",
      "Pendaftar"
    ],
    "servis": "keputusan",
    "pelaku": "Pendaftar"
  },
  {
    "zh": "批准后等公司付注册费：通知后 48 小时内。",
    "zhLook": "48 小时自通知起算（K-805），逾期申请作废。",
    "peranan": [
      "Pegawai"
    ],
    "servis": "fi",
    "pelaku": "Pegawai"
  },
  {
    "zh": "已批准的记录：No. LRMP、最终标签、注册证书。",
    "zhLook": "产物三件：电子证书、带二维码的标签、公众可查的记录。",
    "peranan": [
      "Pegawai"
    ],
    "servis": "fi",
    "pelaku": "Pegawai"
  },
  {
    "zh": "公司端付款清单：发票由系统生成，官员不手开。",
    "zhLook": "发票由系统生成，付款走 e-Pay。",
    "peranan": [
      "Syarikat"
    ],
    "servis": "bayaran",
    "pelaku": "Syarikat"
  },
  {
    "zh": "审计留痕：谁、做了什么、对哪个对象、什么时候。",
    "zhLook": "每行四个事实，且可导出 CSV。",
    "peranan": [
      "Pentadbir"
    ],
    "servis": "audit",
    "pelaku": "Pentadbir"
  }
];

/* ── page helpers ─────────────────────────────────────────────────────────── */

async function caption(page, s) {
  const n = stepNo;
  await page.evaluate(
    ({ ms, en, look, zh, zhLook, n, total, lang }) => {
      window.__demoLook = look;
      window.__langZh = lang === 'zh';
      window.__demoZh = zh;
      window.__demoZhLook = zhLook;
      let bar = document.getElementById('demo-cap');
      if (!bar) {
        bar = document.createElement('div');
        bar.id = 'demo-cap';
        bar.style.cssText = [
          'position:fixed', 'left:0', 'right:0', 'bottom:0', 'z-index:2147483647',
          'background:#0d2036', 'color:#fff', 'font:14px/1.45 system-ui,-apple-system,Segoe UI,Roboto,sans-serif',
          'padding:12px 18px', 'box-shadow:0 -6px 24px rgba(0,0,0,.28)', 'display:flex', 'gap:14px', 'align-items:flex-start',
        ].join(';');
        bar.innerHTML = '<div id="demo-cap-n" style="flex:0 0 auto;background:#1d4e86;border-radius:6px;padding:3px 8px;font-weight:600;font-size:12.5px"></div>' +
          '<div style="min-width:0"><div id="demo-cap-ms" style="font-weight:600"></div><div id="demo-cap-en" style="opacity:.85;font-size:13px;margin-top:2px"></div></div>' +
          '<div id="demo-cap-e" style="flex:0 0 auto;margin-left:auto;border:1px solid #33517a;border-radius:6px;padding:3px 8px;font-size:11.5px;opacity:.85"></div>';
        document.body.appendChild(bar);
        document.documentElement.style.paddingBottom = '86px';
      }
      bar.querySelector('#demo-cap-n').textContent = `${n} / ${total}`;
      const chip = bar.querySelector('#demo-cap-e');
      if (chip) chip.textContent = lang === 'zh' ? '按 E 看中文讲解' : 'E = penerangan / explanation';
      const a = bar.querySelector('#demo-cap-ms'), b = bar.querySelector('#demo-cap-en');
      if (lang === 'zh') {
        a.textContent = zh || ms; a.style.display = '';
        b.textContent = en; b.style.display = 'none';
      } else {
        a.textContent = ms; a.style.display = lang === 'en' ? 'none' : '';
        b.textContent = en; b.style.display = lang === 'ms' ? 'none' : '';
      }
      bar.dataset.step = String(n);

      // the explanation panel: press E to switch attention between the live screen and the explanation
      let ex = document.getElementById('demo-explain');
      if (!ex) {
        ex = document.createElement('div');
        ex.id = 'demo-explain';
        ex.style.cssText = ['position:fixed', 'inset:0', 'z-index:2147483646', 'display:none',
          'align-items:center', 'justify-content:center', 'background:rgba(7,16,28,.975)', 'padding:32px',
          'font:16px/1.6 system-ui,-apple-system,Segoe UI,Roboto,sans-serif', 'color:#fff'].join(';');
        ex.innerHTML = '<div style="max-width:820px">' +
          '<div id="demo-explain-n" style="font-size:12.5px;letter-spacing:.08em;text-transform:uppercase;opacity:.7"></div>' +
          '<h2 id="demo-explain-t" style="font-size:26px;line-height:1.3;margin:10px 0 14px"></h2>' +
          '<div id="demo-explain-look" style="font-size:18px;line-height:1.55"></div>' +
          '<div id="demo-explain-hint" style="margin-top:22px;font-size:12.5px;opacity:.65"></div></div>';
        document.body.appendChild(ex);
      }
      ex.querySelector('#demo-explain-n').textContent = `${n} / ${total}`;
      const zhT = window.__demoZh || '';
      const zhL = window.__demoZhLook || '';
      if (window.__langZh) {
        ex.querySelector('#demo-explain-t').textContent = zhT || ms;
        ex.querySelector('#demo-explain-look').textContent = zhL;
        ex.querySelector('#demo-explain-hint').textContent = '再按 E 返回实机画面 · E lagi untuk kembali';
      } else {
        ex.querySelector('#demo-explain-t').textContent = ms + '\n' + en;
        ex.querySelector('#demo-explain-look').textContent = look[0] ? look[0] + '\n' + look[1] : '';
        ex.querySelector('#demo-explain-hint').textContent = 'Tekan E untuk kembali ke skrin · Press E to go back to the screen';
      }

      if (!window.__demoKeys) {
        window.__demoKeys = true;
        document.addEventListener('keydown', (ev) => {
          if (ev.key === 'e' || ev.key === 'E') {
            const p = document.getElementById('demo-explain');
            if (p) p.style.display = p.style.display === 'none' ? 'flex' : 'none';
          }
        });
      }
    },
    { ms: s.ms, en: s.en, look: LOOK[n - 1] || ['', ''], zh: (META[n - 1] || {}).zh || '', zhLook: (META[n - 1] || {}).zhLook || '', n, total: steps.length, lang: LANG },
  );
}

async function settle(page, ms = 700) {
  await page.waitForLoadState('domcontentloaded').catch(() => {});
  await wait(ms);
}

async function go(page, path, ms = 900) {
  await page.goto(BASE + path, { waitUntil: 'domcontentloaded' });
  await page.waitForLoadState('networkidle').catch(() => {});
  await settle(page, ms);
}

/** Click the first control whose visible text matches; returns the text it clicked. */
async function click(page, re, { tag = 'button, a', nth = 0, waitFor = 900 } = {}) {
  const loc = page.locator(tag).filter({ hasText: re });
  await loc.first().waitFor({ state: 'visible', timeout: 15000 }).catch(() => {});
  const count = await loc.count();
  if (!count) throw new Error(`tiada kawalan sepadan ${re} (${tag})`);
  const target = loc.nth(Math.min(nth, count - 1));
  await target.scrollIntoViewIfNeeded().catch(() => {});
  const label = (await target.innerText().catch(() => '')).replace(/\s+/g, ' ').trim().slice(0, 60);
  await target.click({ timeout: 8000 });
  await settle(page, waitFor);
  return label;
}

/** Wait until the named control is enabled (a form that is not valid yet keeps its button disabled). */
async function waitEnabled(page, re, timeout = 20000) {
  const t0 = Date.now();
  while (Date.now() - t0 < timeout) {
    const b = page.locator('button').filter({ hasText: re }).first();
    if (await b.count()) {
      if (await b.isEnabled().catch(() => false)) return true;
    }
    await wait(400);
  }
  return false;
}

async function logout(page, portal) {
  if (!/^https?:/i.test(page.url())) await page.goto(BASE + '/', { waitUntil: 'domcontentloaded' }).catch(() => {});
  const ok = await page.evaluate(async (p) => {
    const m = document.cookie.match(/XSRF-TOKEN=([^;]+)/);
    if (!m) return false;
    const r = await fetch(`/${p}/logout`, {
      method: 'POST',
      headers: { 'X-XSRF-TOKEN': decodeURIComponent(m[1]), Accept: 'text/html' },
      credentials: 'same-origin',
    });
    return r.ok;
  }, portal).catch(() => false);
  await wait(700);
  return ok;
}

/** A demo company whose monthly application quota is not used up. */
async function pickCompany(page) {
  if (COMPANY) return String(COMPANY);
  const candidates = ['Syarikat Kimia Pertanian', 'AgroProtect', 'GlobalChem', 'Bio-Agri', 'Pesticide Holdings'];
  for (const name of candidates) {
    await logout(page, 'industri');
    await go(page, '/industri/login', 1300);
    await page.getByText(/Lihat Akaun Demo/i).first().click({ timeout: 6000 }).catch(() => {});
    await wait(600);
    const btn = page.locator('button, a').filter({ hasText: new RegExp(name, 'i') }).first();
    if (!(await btn.count())) continue;
    await btn.click().catch(() => {});
    await page.waitForLoadState('networkidle').catch(() => {});
    await wait(1600);
    // make sure the account really switched
    const dash = await page.locator('body').innerText().catch(() => '');
    if (!new RegExp(name, 'i').test(dash)) continue;
    await go(page, '/industri/permohonan/mula', 1500);
    const penuh = await page.getByText(/Had permohonan bulan ini sudah dicapai/i).count();
    if (!penuh) return name;
  }
  throw new Error('semua syarikat demo sudah mencapai had permohonan bulan ini');
}

async function loginCompany(page, name = 'Syarikat Kimia Pertanian') {
  await logout(page, 'pegawai');
  await go(page, '/industri/login', 1200);
  await page.getByText(/Lihat Akaun Demo/i).first().click({ timeout: 8000 }).catch(() => {});
  await wait(600);
  await click(page, new RegExp(name, 'i'), { tag: 'button, a', waitFor: 2600 });
}

async function loginOfficer(page, email = 'admin@doa.gov.my') {
  await logout(page, 'industri');
  await go(page, '/pegawai/login', 900);
  await click(page, /Lihat Akaun Demo/i, { tag: 'button, a', waitFor: 1200 });
  const row = page.locator('li').filter({ hasText: new RegExp(email.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'i') }).first();
  await row.waitFor({ state: 'visible', timeout: 12000 }).catch(() => {});
  if (!(await row.count())) throw new Error(`akaun demo ${email} tidak dijumpai`);
  await row.click();
  await settle(page, 2600);
}

async function openStageRecord(page, stageText, mustHave = null) {
  await go(page, '/pegawai/permohonan', 1300);
  for (let p = 1; p <= 8; p++) {
    const rows = page.locator('tbody tr').filter({ hasText: new RegExp(stageText, 'i') });
    const n = await rows.count();
    for (let i = 0; i < n; i++) {
      const row = rows.nth(i);
      const semak = row.locator('a').filter({ hasText: /Semak|Buka/i }).first();
      const anchor = (await semak.count()) ? semak : row.locator('a').first();
      const href = await anchor.getAttribute('href').catch(() => null);
      if (!href) continue;
      await page.goto(new URL(href, BASE).toString(), { waitUntil: 'domcontentloaded' });
      await page.waitForLoadState('networkidle').catch(() => {});
      await settle(page, 1200);
      if (!mustHave) return href;
      if (await page.locator('button').filter({ hasText: mustHave }).count()) return href;
    }
    const next = page.locator('a,button').filter({ hasText: /^(›|»|Seterusnya|Next)/i }).first();
    if (!(await next.count())) break;
    await next.click().catch(() => {});
    await settle(page, 1000);
  }
  throw new Error(`tiada rekod pada peringkat «${stageText}»`);
}

/* ── the walkthrough ──────────────────────────────────────────────────────── */

function step(ms, en, run) {
  steps.push({ ms, en, run });
}

step(
  'Syarikat masuk melalui portal industri. Akaun demo dipilih terus — tiada kata laluan ditaip.',
  'The company signs in at the industry portal. A demo account is picked directly — no password typed.',
  async (page) => {
    await logout(page, 'pegawai');
    await go(page, '/industri/login', 1200);
  },
);

step(
  'Papan pemuka syarikat: apa yang perlu dibuat hari ini, dan permohonan mana yang menunggu.',
  'The company dashboard: what is due today, and which application is waiting.',
  async (page) => {
    ctx.syarikat = ctx.syarikat || (await pickCompany(page));
    await click(page, new RegExp(ctx.syarikat, 'i'), { tag: 'button, a', waitFor: 2400 });
  },
);

step(
  'Senarai permohonan: 21 rekod demo pada peringkat berbeza (draf, dihantar, kelulusan nama, selesai).',
  'The application list: 21 demo records across stages (draft, submitted, name approval, done).',
  async (page) => {
    await go(page, '/industri/permohonan', 1500);
  },
);

step(
  'Permohonan baharu bermula dengan saringan. Butang «Isi data contoh» mengisi jawapan contoh.',
  'A new application starts with screening. «Isi data contoh» fills a sample answer set.',
  async (page) => {
    await go(page, '/industri/permohonan/mula', 1600);
    await page.evaluate(() => {
      const s = document.querySelector('select');
      if (s && s.selectedIndex === 0) {
        s.selectedIndex = 1;
        s.dispatchEvent(new Event('change', { bubbles: true }));
      }
    });
    await wait(700);
    await click(page, /Isi data contoh/i, { tag: 'button', waitFor: 1200 });
    // the sample button fills asynchronously: wait for the trade name to appear
    for (let i = 0; i < 20; i++) {
      const v = await page.locator('#srg-nama').inputValue().catch(() => '');
      if (v && v.trim().length > 2) break;
      await wait(300);
    }
    await click(page, /Semak nama/i, { tag: 'button', waitFor: 1600 });
  },
);

step(
  'Perawis aktif disemak silang dengan MyPesticide, Jadual Pertama Akta 149 dan Perintah Akta.',
  'The active ingredient is cross-checked against MyPesticide, the First Schedule of Act 149 and the Orders.',
  async (page) => {
    await page.evaluate(() => {
      const h = [...document.querySelectorAll('h2,h3,legend,strong')].find((x) => /Perawis aktif/i.test(x.textContent || ''));
      if (h) h.scrollIntoView({ block: 'center' });
    });
    await wait(1200);
  },
);

step(
  'Dihantar untuk semakan nama dagangan: rekod baharu dicipta dan pemohon boleh menjejaki statusnya.',
  'Sent for trade-name review: a new record is created and the applicant can follow its status.',
  async (page) => {
    let sedia = await waitEnabled(page, /Hantar untuk semakan nama dagangan/i, 12000);
    if (!sedia) {
      await click(page, /Semak nama/i, { tag: 'button', waitFor: 1600 }).catch(() => {});
      sedia = await waitEnabled(page, /Hantar untuk semakan nama dagangan/i, 12000);
    }
    if (!sedia) throw new Error('butang hantar kekal tidak aktif — borang belum lengkap');
    await click(page, /Hantar untuk semakan nama dagangan/i, { tag: 'button', waitFor: 2800 });
    if (!/\/permohonan\/\d+$/.test(new URL(page.url()).pathname)) throw new Error('permohonan tidak dihantar');
    ctx.rekod = page.url();
  },
);

step(
  'Pegawai masuk. Tugasan Saya menyenaraikan kerja yang benar-benar menunggu tindakan.',
  'The officer signs in. «Tugasan Saya» lists the work that is actually waiting for action.',
  async (page) => {
    await loginOfficer(page, 'admin@doa.gov.my');
  },
);

step(
  'Peti masuk permohonan: setiap baris menyebut peringkatnya, jadi pegawai tahu apa yang perlu dibuat.',
  'The application inbox: every row names its stage, so the officer knows what to do next.',
  async (page) => {
    await go(page, '/pegawai/permohonan', 1800);
  },
);

step(
  'Permohonan yang baru dihantar: sistem menyatakan siapa yang ditunggu, dan sama ada ada tindakan untuk pegawai ini.',
  'The newly submitted application: the system names who it waits on, and whether this officer has anything to do.',
  async (page) => {
    const id = (ctx.rekod || '').split('/').filter(Boolean).pop();
    if (!id) throw new Error('rekod baharu tidak dijejaki');
    await page.goto(BASE + '/pegawai/permohonan/' + id, { waitUntil: 'domcontentloaded' });
    await page.waitForLoadState('networkidle').catch(() => {});
    await settle(page, 1800);
  },
);

step(
  'Tindakan pengesahan nama: ulasan wajib, kemudian hantar kepada Ketua Unit Pelabelan.',
  'The name-review action: a remark is required, then it goes to the Label Unit head.',
  async (page) => {
    const ta = page.locator('textarea').first();
    if (await ta.count()) {
      await ta.fill('Nama dagangan disemak: tiada nama sama ejaan atau sama bunyi dalam Senarai Racun Berdaftar. Disyorkan lulus.');
      await wait(400);
    }
    await click(page, /Hantar kepada KU/i, { tag: 'button', waitFor: 2400 });
  },
);

step(
  'Ketua Unit meluluskan nama dagangan: permohonan kembali kepada syarikat untuk melengkapkan Borang A.',
  'The unit head approves the trade name: the application returns to the company to complete Borang A.',
  async (page) => {
    const ta = page.locator('textarea').first();
    if (await ta.count()) {
      await ta.fill('Nama dagangan diluluskan. Borang A boleh dibuka oleh syarikat.');
      await wait(400);
    }
    await click(page, /KU lulus nama dagangan/i, { tag: 'button', waitFor: 2400 });
  },
);

step(
  'Rekod contoh pada peringkat Penilaian Teknikal: hari berlalu, siapa ditunggu, dan tindakan yang ada.',
  'A sample record at Technical Review: days elapsed, who it waits on, and the actions available.',
  async (page) => {
    try {
      ctx.teknikal = await openStageRecord(page, 'Penilaian Teknikal', /Hantar kuiri/i);
      ctx.kuiriId = ctx.teknikal.split('/').filter(Boolean).pop();
    } catch {
      ctx.teknikal = null;
      ctx.amaran = 'Tiada rekod pada peringkat Penilaian Teknikal dalam data demo (kuiri setiap larian menggunakan satu).';
    }
  },
);

step(
  'Menghantar kuiri: ulasan wajib, dan kuiri itu terikat pada bab yang disemak.',
  'Sending a query: the remark is mandatory, and the query is tied to the chapter under review.',
  async (page) => {
    if (!ctx.teknikal) return;
    await click(page, /Hantar kuiri/i, { tag: 'button', waitFor: 900 });
    const ta = page.locator('textarea').first();
    await ta.fill('Bab 3: nyatakan kaedah analisis mancozeb dan had pengesanan (LOD/LOQ) bagi produk WP.');
    await wait(500);
    await click(page, /Hantar kuiri/i, { tag: 'button', waitFor: 2400 });
  },
);

step(
  'Status bertukar kepada «Menunggu jawapan syarikat» — pemohon kini yang ditunggu, bukan pegawai.',
  'The status turns to «Menunggu jawapan syarikat» — the applicant is now the one being waited on.',
  async () => {
    /* the previous step already lands here; this caption holds on the changed screen */
  },
);

step(
  'Syarikat melihat kuiri bersama tempoh menjawab: 5 hari bekerja, hingga 21 Disember 2026.',
  'The company sees the query with its deadline: 5 working days, until 21 December 2026.',
  async (page) => {
    if (!ctx.teknikal || !ctx.kuiriId) return;
    await loginCompany(page, ctx.syarikat || 'AgroProtect');
    await go(page, '/industri/permohonan/' + ctx.kuiriId, 1800);
    await wait(900);
  },
);

step(
  'Borang A menunjukkan kuiri itu pada bab berkenaan, dengan ruang jawapan pada skrin yang sama.',
  'Borang A shows that query on the chapter concerned, with the answer field on the same screen.',
  async (page) => {
    if (!ctx.teknikal) return;
    const jawab = page.locator('a').filter({ hasText: /Jawab kuiri/i }).first();
    const href = await jawab.getAttribute('href').catch(() => null);
    if (href) { await page.goto(new URL(href, BASE).toString(), { waitUntil: 'domcontentloaded' }); await page.waitForLoadState('networkidle').catch(() => {}); await settle(page, 1800); }
    else await click(page, /Jawab kuiri/i, { tag: 'a, button', waitFor: 2200 });
  },
);

step(
  'Penilaian Label: selepas empat unit teknikal lulus, label disemak sebelum keputusan.',
  'Label Review: after the four technical units pass, the label is reviewed before the decision.',
  async (page) => {
    await loginOfficer(page, 'admin@doa.gov.my');
    await openStageRecord(page, 'Penilaian Label').catch(() => null);
  },
);

step(
  'Keputusan Lembaga: keputusan dibuat oleh manusia, sistem hanya merekod siapa, bila dan atas dasar apa.',
  'Board decision: the decision is made by people; the system records who, when and on what basis.',
  async (page) => {
    await go(page, '/pegawai/permohonan', 1200);
    await openStageRecord(page, 'Keputusan Lembaga').catch(() => null);
  },
);

step(
  'Bayar Fi Pendaftaran: selepas diluluskan, syarikat ada 48 jam untuk membayar fi kelas produk.',
  'Registration fee: once approved, the company has 48 hours to pay the class fee.',
  async (page) => {
    await go(page, '/pegawai/permohonan', 1200);
    await openStageRecord(page, 'Bayar Fi').catch(() => null);
  },
);

step(
  'Rekod yang sudah diluluskan: No. LRMP, label akhir dan sijil perakuan pendaftaran.',
  'An approved record: its LRMP number, the final label and the registration certificate.',
  async (page) => {
    await go(page, '/pegawai/permohonan', 1200);
    await openStageRecord(page, 'Diluluskan').catch(() => null);
  },
);

step(
  'Bayaran di portal syarikat: invois dijana sistem, bukan ditaip oleh pegawai.',
  'Payments in the company portal: invoices are generated by the system, not typed by an officer.',
  async (page) => {
    await loginCompany(page, ctx.syarikat || 'Syarikat Kimia Pertanian');
    await go(page, '/industri/bayaran', 1800);
  },
);

step(
  'Jejak audit: tindakan yang baru dilakukan muncul dengan pengguna, tindakan, objek dan masa.',
  'The audit trail: the actions just performed appear with the user, the action, the object and the time.',
  async (page) => {
    await loginOfficer(page, 'admin@doa.gov.my');
    await go(page, '/pegawai/audit', 1800);
    await click(page, /^Tapis$/i, { tag: 'button', waitFor: 1500 }).catch(() => {});
  },
);

step(
  'Tamat. Semua yang berubah dalam demo ini boleh dilihat semula di Log Audit, dan dieksport sebagai CSV.',
  'End. Everything changed in this demo can be reviewed again in the Audit Log and exported as CSV.',
  async () => {
    /* closing card */
  },
);

/* ── run ──────────────────────────────────────────────────────────────────── */

const browser = await chromium.launch({ headless: HEADLESS, channel: 'chrome' });
const context = await browser.newContext({ viewport: { width: 1440, height: 960 }, locale: 'ms-MY' });
const page = await context.newPage();

console.log(`\n  MyLRMP demo — ${BASE}   bahasa: ${LANG}   langkah: ${steps.length}${HEADLESS ? '   (headless)' : ''}\n`);

const shows = (i) => {
  const m = META[i - 1] || {};
  if (PERANAN && !(m.peranan || []).includes(PERANAN)) return false;
  if (SERVIS && SERVIS !== 'penuh' && m.servis !== SERVIS) return false;
  return true;
};

for (stepNo = 1; stepNo <= steps.length; stepNo++) {
  const s = steps[stepNo - 1];
  const visible = shows(stepNo);
  const line = `  ${String(stepNo).padStart(2, '0')}/${steps.length}  ${visible ? (LANG_ZH ? (META[stepNo - 1].zh || s.ms) : s.ms) : '(latar) ' + s.ms}`;
  process.stdout.write(line + '\n');
  try {
    await s.run(page, { stepNo });
    if (!visible) { await wait(120); continue; }
    await caption(page, s);
    if (SHOTS) {
      fs.mkdirSync(SHOTS, { recursive: true });
      await page.screenshot({ path: path.join(SHOTS, `${String(stepNo).padStart(2, '0')}.png`) }).catch(() => {});
    }
    // dev flag: open the explanation panel on this step (checks the E key), then close it
    if (String(flag('exAt', '')) === String(stepNo)) {
      await page.keyboard.press('e');
      await wait(400);
      if (SHOTS) await page.screenshot({ path: path.join(SHOTS, `explain-${stepNo}.png`) }).catch(() => {});
      await page.keyboard.press('e');
    }
    await pause();
    if (!STEP_MODE) await wait(DWELL);
  } catch (err) {
    failures.push({ step: stepNo, ms: s.ms, error: String(err.message || err) });
    console.log(`        ! ${err.message || err}`);
    await caption(page, { ms: 'Langkah ini tidak dapat dijalankan: ' + (err.message || err), en: 'This step could not run: ' + (err.message || err) }).catch(() => {});
    await wait(1200);
  }
}

console.log(`\n  selesai. ${steps.length - failures.length}/${steps.length} langkah berjaya.`);
if (failures.length) {
  console.log('  langkah yang gagal:');
  for (const f of failures) console.log(`   - ${f.step}: ${f.error}`);
}
console.log('  skrin terakhir dibiarkan terbuka; tutup tetingkap untuk tamat.\n');

if (rl) rl.close();
if (!HEADLESS) await new Promise((res) => page.once('close', res));
await browser.close();
