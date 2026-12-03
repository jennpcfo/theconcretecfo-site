/* Checks the free check's math, taken straight from site/check.html, against SPEC.md §7 test cases 1-4.
   Run: node tests/calc.test.js   (from the repo root; no packages needed).
   It runs the page's own code, from its settings down to calc(), so what is tested is what ships. */
'use strict';
const isNode = typeof process !== 'undefined' && process.versions && process.versions.node;
const root = isNode ? require('path').join(__dirname, '..') : '.';
const read = p => isNode ? require('fs').readFileSync(require('path').join(root, p), 'utf8') : readFile(p);
const log = (...a) => (typeof console !== 'undefined' ? console.log(...a) : print(a.join(' ')));

const html = read('site/check.html');
const script = html.split('<script>')[1].split('</script>')[0];
const from = script.indexOf('/* ===== ASSUMPTIONS'), to = script.indexOf('/* ===== RESULTS');
if (from < 0 || to < 0) throw new Error('check.html no longer has the ASSUMPTIONS ... RESULTS sections');
const sample = script.match(/const SAMPLE = \{[\s\S]*?\};\n/);
if (!sample) throw new Error('check.html no longer has const SAMPLE');

// The page's code runs with no browser: localStorage is missing, which its try/catch already allows for.
const page = new Function(script.slice(from, to) + sample[0] +
  '\nreturn {calc, seasonDays, workDays, blank, SAMPLE, use: v => { s = v; }, fmt};')();

const fresh = over => Object.assign(page.blank(), JSON.parse(JSON.stringify(page.SAMPLE)), over || {});
const run = state => { page.use(state); return Object.assign({seasonDays: page.seasonDays()}, page.calc(state)); };

let failures = 0;
const eq = (what, got, want) => {
  const ok = got === want;
  if (!ok) failures++;
  log(`${ok ? 'ok  ' : 'FAIL'} ${what}: ${got}${ok ? '' : ` (expected ${want})`}`);
};
const $ = page.fmt;

log('Case 1: the "See an example" answers');
let r = run(fresh());
eq('monthly bills', $(r.monthlyOH), '$1,940');
eq('season days', r.seasonDays, 195);
eq('working days', r.days, 155);
eq('Get Out of Bed Cost', $(r.gob), '$150');
eq('pay per day', $(r.payDay), '$387');
eq('every crew-day', $(r.gob + r.payDay), '$537');
eq('3-day job, Get Out of Bed Cost', $(r.gob * 3), '$450');
eq('3-day job, your pay', $(r.payDay * 3), '$1,161');
eq('3-day job, total', $((r.gob + r.payDay) * 3), '$1,611');
eq('winter bills', $(r.winterOH), '$5,820');
eq('winter pay', $(r.winterPay), '$15,000');
eq('set-aside a month', $(r.setAside), '$2,313');
eq('pay a month while pouring', $(r.seasonMonthPay), '$6,667');

log('Case 2: same, 2 crews');
r = run(fresh({crews: '2'}));
eq('crew-days', r.crewDays, 310);
eq('Get Out of Bed Cost', $(r.gob), '$75');

log('Case 3: same, 12 months');
r = run(fresh({months: '12'}));
eq('slow months (0 = no winter section)', r.off, 0);

log('Case 4: pay question skipped');
r = run(fresh({payHow: 'skip'}));
eq('yearly pay (0 = only the Get Out of Bed Cost column)', r.payYear, 0);
eq('winter pay (bills only)', r.winterPay, 0);
eq('Get Out of Bed Cost unchanged', $(r.gob), '$150');

if (failures) { log(`${failures} check(s) failed`); if (isNode) process.exit(1); else throw new Error('failed'); }
log('all calc checks passed');
