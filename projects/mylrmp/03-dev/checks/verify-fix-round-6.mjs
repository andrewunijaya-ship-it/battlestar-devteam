// Fix round 6 verification - TC-001 KPI row 2x2 clamp raised 1100px -> 1240px (CR R6 B1).
// Checks: the new media query exists once in both trees, the old 1100px bound is
// absent, the comment names 960-1240px and CR R6 B1, it sits inside the TC-001
// revamp block, and IndustriLayout.vue still compiles as an SFC.
// Usage: node verify-fix-round-6.mjs
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const require = createRequire('C:/Users/Admin/work/mylrmp2/package.json');
const { parse, compileTemplate, compileStyle } = require('@vue/compiler-sfc');

const TREES = [
  'C:/Users/Admin/Downloads/mylrmp2-irfan_dev/mylrmp2-irfan_dev',
  'C:/Users/Admin/work/mylrmp2',
];

const NEW_MEDIA = '@media (max-width: 1240px) and (min-width: 960px) {';
const OLD_MEDIA = '@media (max-width: 1100px) and (min-width: 960px) {';
const NEW_COMMENT =
  '/* 960-1240px: four KPI cards cannot hold a two-word Malay label beside the sidebar; CR R6 B1 - the sidebar leaves <230px cards above that, so go 2x2 early. */';
const NEW_RULE =
  '.industri-shell .kpi-row { grid-template-columns: repeat(2, minmax(0, 1fr)); }';
const REVAMP_MARK = '/* ─── TC-001 revamp: primary KPI emphasis';

let fail = 0;
const log = (ok, msg) => {
  console.log((ok ? 'PASS ' : 'FAIL ') + msg);
  if (!ok) fail++;
};

for (const tree of TREES) {
  const file = path.join(tree, 'resources/js/Layouts/IndustriLayout.vue');
  const src = fs.readFileSync(file, 'utf8');
  console.log(`--- ${file}`);

  const count = (needle) => src.split(needle).length - 1;
  log(count(NEW_MEDIA) === 1, `new 1240px media query occurs exactly once: ${count(NEW_MEDIA)}`);
  log(count(OLD_MEDIA) === 0, `old 1100px media query absent: ${count(OLD_MEDIA)}`);
  log(src.includes(NEW_COMMENT), 'new comment (960-1240px + CR R6 B1) present');
  log(src.includes(NEW_RULE), '2x2 grid-template rule present');
  log(src.indexOf(REVAMP_MARK) < src.indexOf(NEW_MEDIA),
    'media query sits after the TC-001 revamp marker');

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
