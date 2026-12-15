import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { resolve, join } from 'node:path';
const root = resolve(process.argv[2] ?? '.');
const browser = process.argv[3] ?? 'chromium';
const skill = join(root, '.agent/skills/AnimForge/scroll-animations');
const runner = join(skill,'scripts/scrollshot.mjs');
const tmp = mkdtempSync(join(tmpdir(),'devforge-scroll-'));
function run(name, flags, expected) {
  const out = join(tmp,name);
  const result = spawnSync(process.execPath,[runner,join(skill,'tests/fixtures',name+'.html'),out,'--wait','60','--settle','50','--browser',browser,...flags],{encoding:'utf8',timeout:120000});
  assert.equal(result.status,expected,result.stderr+'\n'+result.stdout);
  return expected===2?null:JSON.parse(readFileSync(join(out,'report.json'),'utf8'));
}
try {
  const good=run('index',['--reduced','--reverse','--moving-ranges','25:50'],0);
  for(const name of ['desktop','mobile','reduced-desktop','reduced-mobile']){
    assert.ok(good.views[name],name);
    assert.ok(good.views[name].shots.every(s=>s.reached!==false),name);
  }
  assert.ok(good.views.desktop.shots.some(s=>s.direction==='reverse'));
  assert.deepEqual(good.blocking,[]);
  const hold=run('stuck',['--only','desktop'],0);
  assert.ok(hold.notes.some(n=>n.includes('identical')));
  const stuck=run('stuck',['--only','desktop','--moving-ranges','25:50'],1);
  assert.ok(stuck.blocking.some(n=>n.includes('expected movement')));
  const broken=run('broken',['--only','desktop'],1);
  assert.ok(broken.blocking.some(n=>/error|broken image/i.test(n)));
  run('index',['--stops','100,0'],2);
  console.log('Scrollshot fixture assertions passed for '+browser);
} finally { rmSync(tmp,{recursive:true,force:true}); }
