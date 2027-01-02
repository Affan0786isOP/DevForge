// Optional local integration; requires already available FFmpeg/ffprobe and image dependencies.
// No installation, network, or browser downloads. Run explicitly with node --test runtime.integration.mjs.
import test from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, rmSync, unlinkSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { spawnSync } from "node:child_process";
const here=dirname(fileURLToPath(import.meta.url));
test("synthetic media extraction, strict comparison, contact sheet and deliberate failures",()=>{
 const cwd=mkdtempSync(join(tmpdir(),"rea-integration-"));
 const exec=(cmd,args,expect=0)=>{
  const r=spawnSync(cmd,args,{cwd,encoding:"utf8",timeout:30_000,maxBuffer:2<<20});
  assert.equal(r.status,expect,`${cmd} ${args[0]}: ${r.stderr}\n${r.stdout}`);
  return r.stdout;
 };
 const script=(name,args,expect=0)=>exec(process.execPath,[join(here,name+".ts"),...args],expect);
 try{
  for(const [name,filter] of [["source","testsrc2=size=128x96:rate=25"],["changed","testsrc2=size=128x96:rate=25,negate"]]){
   exec("ffmpeg",["-v","error","-nostdin","-f","lavfi","-i",filter,"-t","0.8","-c:v","mpeg4","-threads","1",name+".mp4"]);
  }
  for(const [input,out] of [["source","a"],["source","b"],["changed","c"]])script("frames",["--in",input+".mp4","--out",".reanimate/"+out,"--fps","25","--end","0.8"]);
  script("compare",["--ref",".reanimate/a","--clone",".reanimate/b","--out",".reanimate/equal"]);
  const report=JSON.parse(readFileSync(join(cwd,".reanimate/equal/report.json"),"utf8"));
  assert.equal(report.compared,20);assert.equal(report.meanMismatch,0);assert.deepEqual(report.pass,{pixels:true,timing:true});
  script("compare",["--ref",".reanimate/a","--clone",".reanimate/c","--out",".reanimate/changed"],2);
  script("sheet",["compare","--ref",".reanimate/a","--clone",".reanimate/b","--diff",".reanimate/equal/diff","--out",".reanimate/sheets","--every","4"]);
  assert.ok(existsSync(join(cwd,".reanimate/sheets/sheet-01.png")));
  assert.ok(existsSync(join(cwd,".reanimate/sheets/sheets.json")));
  // A 5 fps source and a variable-rate source keep their own cadence when resampled to 25 fps.
  exec("ffmpeg",["-v","error","-nostdin","-f","lavfi","-i","testsrc2=size=128x96:rate=5","-t","0.8","-c:v","mpeg4","-threads","1","slow.mp4"]);
  exec("ffmpeg",["-v","error","-nostdin","-f","lavfi","-i","testsrc2=size=128x96:rate=25","-t","0.8","-vf","select='lt(n,5)+gte(n,15)'","-fps_mode","vfr","-c:v","mpeg4","-threads","1","vfr.mp4"]);
  for(const [input,interval] of [["slow",200],["vfr",440]]){
   for(const copy of ["1","2"])script("frames",["--in",input+".mp4","--out",".reanimate/"+input+copy,"--fps","25","--end","0.8"]);
   const meta=JSON.parse(readFileSync(join(cwd,".reanimate/"+input+"1/frames.json"),"utf8"));
   assert.equal(meta.sourceIntervalMs,interval);assert.ok(meta.sourceTimestampsMs.length>1);
   script("compare",["--ref",".reanimate/"+input+"1","--clone",".reanimate/"+input+"2","--out",".reanimate/"+input+"-report"],2);
   const coarse=JSON.parse(readFileSync(join(cwd,".reanimate/"+input+"-report/report.json"),"utf8"));
   assert.equal(coarse.timingResolutionMs,interval);assert.equal(coarse.timingKnown,false);assert.deepEqual(coarse.pass,{pixels:true,timing:false});
  }
  unlinkSync(join(cwd,".reanimate/b/0002.png"));
  script("compare",["--ref",".reanimate/a","--clone",".reanimate/b","--out",".reanimate/incomplete"],1);
  assert.ok(!existsSync(join(cwd,".reanimate/incomplete/report.json")));
  const fit=JSON.parse(script("easing",["--series","[[0,0],[100,1],[200,2],[300,3],[400,4]]"]));
  assert.equal(fit.bestFits[0].name,"linear");assert.equal(fit.bestFits[0].rmse,0);
  script("capture",["--url","https://example.com","--authorize-origin","https://example.com","--clip","0,0,10,10","--out",".reanimate/denied"],1);
  assert.ok(!existsSync(join(cwd,".reanimate/denied")));
 }finally{rmSync(cwd,{recursive:true,force:true});}
});

test("synthetic loopback hover capture using explicitly supplied sandboxed Chromium",{skip:!process.env.REANIMATE_TEST_CHROMIUM},async()=>{
 const {createServer}=await import("node:http");
 const {spawn}=await import("node:child_process");
 const cwd=mkdtempSync(join(tmpdir(),"rea-browser-fixture-"));
 const server=createServer((req,res)=>{
   if(req.url==="/favicon.ico"){res.writeHead(204);res.end();return;}
   res.writeHead(200,{"Content-Type":"text/html"});
   res.end('<!doctype html><style>body{margin:0}#x{width:60px;height:60px;background:red;transition:transform .3s linear}#x:hover{transform:translateX(60px)}</style><div id="x"></div>');
 });
 try{
  await new Promise(resolve=>server.listen(0,"127.0.0.1",resolve));
  const origin="http://127.0.0.1:"+server.address().port;
  const child=spawn(process.execPath,[join(here,"capture.ts"),"--url",origin+"/","--authorize-origin",origin,"--viewport","240x120","--clip","0,0,240,120","--out",".reanimate/capture","--trigger","hover","--target","#x","--track","#x","--duration","600","--fps","10","--chromium",process.env.REANIMATE_TEST_CHROMIUM],{cwd,stdio:["ignore","pipe","pipe"]});
  let stderr="";child.stderr.on("data",b=>stderr+=b.toString());child.stdout.resume();
  const timer=setTimeout(()=>child.kill(),95_000);
  try{const code=await new Promise(resolve=>child.on("exit",resolve));assert.equal(code,0,stderr);}
  finally{clearTimeout(timer);}
  const meta=JSON.parse(readFileSync(join(cwd,".reanimate/capture/frames.json"),"utf8"));
  const track=JSON.parse(readFileSync(join(cwd,".reanimate/capture/track.json"),"utf8"));
  assert.equal(meta.count,7);assert.equal(track.samples.length,7);assert.equal(meta.source,"browser");assert.equal(meta.clock,"real");
  assert.ok(track.samples.at(-1).els["#x"].x>track.samples[0].els["#x"].x);
 }finally{server.close();server.closeAllConnections();rmSync(cwd,{recursive:true,force:true});}
});
