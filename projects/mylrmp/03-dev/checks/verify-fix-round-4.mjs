// Fix round 4 verification - TC-001 KPI baseline offset.
// Checks: the two new selectors exist, the old 1-line primary rule is gone,
// and IndustriLayout.vue still compiles as an SFC (parse + template + style).
// Usage: node verify-fix-round-4.mjs
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const require = createRequire(
  'C:/Users/Admin/work/mylrmp2/package.json'
);
const { parse, compileTemplate, compileStyle } = require('@vue/compiler-sfc');

const TREES = [
  'C:/Users/Admin/Downloads/mylrmp2-irfan_dev/mylrmp2-irfan_dev',
  'C:/Users/Admin/work/mylrmp2',
];

const NEW = [
  '.portal-shell.industri-shell .kpi-row .kpi {',
  '.portal-shell.industri-shell .kpi-row .kpi.kpi-utama {',
];
const REMOVED = '.portal-shell.industri-shell .kpi-row .kpi.kpi-utama { border-top: 3px solid var(--el-biru);';

let fail = 0;
const log = (ok, msg) => {
  console.log((ok ? 'PASS ' : 'FAIL ') + msg);
  if (!ok) fail++;
};

for (const tree of TREES) {
  const file = path.join(tree, 'resources/js/Layouts/IndustriLayout.vue');
  const src = fs.readFileSync(file, 'utf8');
  console.log(`--- ${file}`);

  for (const sel of NEW) log(src.includes(sel), `selector present: ${sel}`);
  log(!src.includes(REMOVED), 'old shorthand primary rule absent');
  log((src.match(/\.portal-shell\.industri-shell \.kpi-row \.kpi \{/g) || []).length === 1,
    'transparent 3px rule occurs exactly once');
  log(src.includes('border-top-width: 3px;'), 'border-top-width: 3px present');
  log(src.includes('border-top-color: transparent;'), 'border-top-color: transparent present');
  log(src.includes('border-top-color: var(--el-biru);'), 'primary border-top-color: var(--el-biru) present');

  const { descriptor, errors } = parse(src, { filename: file });
  log(errors.length === 0, `SFC parse errors: ${errors.length}`);

  const tpl = compileTemplate({
    source: descriptor.template.content,
    filename: file,
    id: 'industri-layout',
  });
  log(tpl.errors.length === 0, `SFC template errors: ${tpl.errors.length}`);

  const styleErrors = [];
  for (const block of descriptor.styles) {
    const out = compileStyle({
      source: block.content,
      filename: file,
      id: 'industri-layout',
      scoped: !!block.scoped,
    });
    styleErrors.push(...out.errors);
  }
  log(styleErrors.length === 0, `SFC style errors: ${styleErrors.length}`);
  if (errors.length || tpl.errors.length || styleErrors.length) {
    console.log('SFC_FAIL');
    for (const e of [...errors, ...tpl.errors, ...styleErrors]) {
      console.log(String(e && e.message ? e.message : e));
    }
  } else {
    console.log('SFC_OK');
  }
}

console.log(fail === 0 ? 'ALL CHECKS PASSED' : `CHECKS FAILED (${fail})`);
process.exit(fail === 0 ? 0 : 1);
