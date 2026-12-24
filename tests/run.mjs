// Quick checks before every push: node tests/run.mjs
import fs from 'fs';
const html = fs.readFileSync(new URL('../index.html', import.meta.url), 'utf8');
const sw = fs.readFileSync(new URL('../sw.js', import.meta.url), 'utf8');
const js = html.match(/<script>([\s\S]*?)<\/script>/)[1];
let fail = 0; const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) fail++; };
try { new Function(js); ok(true, 'script parses'); } catch (e) { ok(false, 'script parses: ' + e.message); }
const v = html.match(/HQ_VERSION='([^']+)'/)?.[1], c = sw.match(/CACHE = '([^']+)'/)?.[1];
ok(v && v === c, `version matches in index.html and sw.js (${v} / ${c})`);
ok(html.includes("const KEY='hq_data_v1'"), 'storage key unchanged (saved data stays readable)');
ok(/function migrate\(\)/.test(js), 'upgrade step present');
ok(/function coachDue\(/.test(js) && /const hDue=/.test(js) && !/h\.days\.includes\(DOW\[parse\(d\)/.test(js), 'Gym habit: every due check goes through hDue (follows the COACH plan)');
ok(/weeks=\{\.\.\.\(old\.weeks/.test(js), 'COACH plan: older weeks are kept, never dropped');
ok(/if\(isTick\(g\)\)return;/.test(js), 'Tick-only goals: recalc never un-achieves them');
ok(/function film\(\)/.test(js) && fs.readdirSync(new URL('../art/', import.meta.url)).concat(fs.readdirSync(new URL('../art/v/', import.meta.url)).map(f=>'v/'+f)).filter(f=>f!=='v').every(f=>sw.includes("'./art/"+f+"'")), 'Every scene picture is saved for offline');
process.exit(fail ? 1 : 0);
