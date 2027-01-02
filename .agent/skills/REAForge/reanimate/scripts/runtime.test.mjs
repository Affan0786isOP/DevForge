import test from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, mkdirSync, symlinkSync, rmSync, writeFileSync, readFileSync, realpathSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, dirname } from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import * as lib from "./lib.ts";
import { parseArgs, number, parseRect, requireRect, outputDir, validateSeries, listFrames, frameBudget } from "./lib.ts";

test("a seek between low-rate frames retains the frame already on screen", t => {
  if (["ffmpeg","ffprobe"].some(cmd=>spawnSync(cmd,["-version"]).error?.code==="ENOENT")) {
    return t.skip("requires FFmpeg and ffprobe");
  }
  const cwd=mkdtempSync(join(tmpdir(),"rea-seek-"));
  try {
    const clip=spawnSync("ffmpeg",["-v","error","-f","lavfi","-i","testsrc2=size=64x64:rate=1:duration=3","-c:v","mpeg4","slow.mp4"],{cwd,encoding:"utf8"});
    assert.equal(clip.status,0,clip.stderr);
    const cli=join(dirname(fileURLToPath(import.meta.url)),"frames.ts");
    const result=spawnSync(process.execPath,[cli,"--in","slow.mp4","--out",".reanimate/seek","--start","0.96","--end","2.96","--fps","10"],{cwd,encoding:"utf8"});
    assert.equal(result.status,0,result.stderr);
    assert.equal(JSON.parse(result.stdout).count,20);
    const first=spawnSync("ffmpeg",["-v","error","-i","slow.mp4","-frames:v","1","first.png"],{cwd,encoding:"utf8"});
    assert.equal(first.status,0,first.stderr);
    assert.deepEqual(readFileSync(join(cwd,".reanimate/seek/0001.png")),readFileSync(join(cwd,"first.png")));
  } finally { rmSync(cwd,{recursive:true,force:true}); }
});

test("rejects malformed, unauthorized or duplicate flags",()=>{
  assert.throws(()=>parseArgs(["--pre-js","alert(1)"],["url"]));
  assert.throws(()=>parseArgs(["--url"],["url"]));
  assert.throws(()=>parseArgs(["--url=a","--url=b"],["url"]));
  assert.throws(()=>number("NaN",0,0,5));
  assert.throws(()=>parseRect("0,0,10,0"));
  assert.throws(()=>requireRect({x:1,y:0,width:5,height:5},5,5));
  assert.throws(()=>frameBudget(302,1,1));
});
test("validates finite and strictly ordered motion tracks",()=>{
  assert.deepEqual(validateSeries([[0,0],[10,1],[20,2],[30,3]]).length,4);
  for(const s of [[[0,0],[0,1],[20,2],[30,3]],[[0,0],[10,null],[20,2],[30,3]],[[0,0],[10,1],[20,2],[30,Infinity]]])assert.throws(()=>validateSeries(s));
});
test("fresh outputs only, rejects traversal, symlinks, non-contiguous frames",()=>{
  const old=process.cwd(),dir=mkdtempSync(join(tmpdir(),"rea-runtime-"));
  try {
    process.chdir(dir);
    assert.throws(()=>outputDir("outside"));
    // macOS exposes the temporary directory through /var -> /private/var.
    assert.equal(outputDir(".reanimate/session"),join(realpathSync(dir),".reanimate/session"));
    assert.throws(()=>outputDir(".reanimate/session"));
    mkdirSync("elsewhere");
    symlinkSync(join(dir,"elsewhere"),".reanimate/link",process.platform==="win32"?"junction":"dir");
    assert.throws(()=>outputDir(".reanimate/link/run"));
    mkdirSync("frames");
    writeFileSync("frames/0001.png","not a real PNG");
    writeFileSync("frames/0003.png","missing frame");
    assert.throws(()=>listFrames("frames"));
  } finally {process.chdir(old);rmSync(dir,{recursive:true,force:true});}
});

test("capture rejects an external origin and injected-JS flags before runtime setup",()=>{
 const cwd=mkdtempSync(join(tmpdir(),"rea-deny-"));
 try{const cli=join(dirname(fileURLToPath(import.meta.url)),"capture.ts");
  for(const args of [["--url","https://example.com","--authorize-origin","https://example.com","--clip","0,0,10,10","--out",".reanimate/deny"],["--pre-js","alert(1)"]]){
   const r=spawnSync(process.execPath,[cli,...args],{cwd,encoding:"utf8"});assert.equal(r.status,1);assert.match(r.stderr,/loopback|Unsupported option/);
  }
 }finally{rmSync(cwd,{recursive:true,force:true});}
});

test("media timing resolution follows the source cadence, not the resampled grid",()=>{
 const grid={source:"media",fps:25};
 const slow=lib.sourceTiming([0,0.2,0.4,0.6],0,0.8);
 assert.equal(slow.intervalMs,200);
 assert.equal(lib.sourceTiming([0.6,0,0.04,0.08],0,0.64).intervalMs,520);
 assert.equal(lib.sourceTiming([0,0.2,0.4],0.25,0.3).intervalMs,200);
 assert.equal(lib.sourceTiming([],0,1),null);
 const known={...grid,sourceIntervalMs:40};
 assert.equal(lib.timingResolutionMs(known,known),40);
 assert.equal(lib.timingResolutionMs(known,{...grid,sourceIntervalMs:slow.intervalMs}),200);
 assert.equal(lib.timingResolutionMs(known,grid),null);
 assert.equal(lib.timingResolutionMs({source:"browser",fps:10},{source:"browser",fps:10}),100);
});

test("paired contact sheets reject captures of different slices",()=>{
 const cwd=mkdtempSync(join(tmpdir(),"rea-sheet-"));
 try{
  // Header-only PNGs: the metadata check must fail before any decoder reads them.
  const png=Buffer.alloc(24);Buffer.from("89504e470d0a1a0a","hex").copy(png);png.write("IHDR",12);png.writeUInt32BE(8,16);png.writeUInt32BE(8,20);
  for(const [dir,start] of [["a",0],["b",0.1]]){
   mkdirSync(join(cwd,dir));
   for(const n of ["0001","0002"])writeFileSync(join(cwd,dir,n+".png"),png);
   writeFileSync(join(cwd,dir,"frames.json"),JSON.stringify({schema:1,source:"media",fps:10,count:2,start,end:start+0.2,crop:null,width:8,height:8,timestampsMs:[0,100]}));
  }
  const cli=join(dirname(fileURLToPath(import.meta.url)),"sheet.ts");
  const r=spawnSync(process.execPath,[cli,"compare","--ref","a","--clone","b","--out",".reanimate/s"],{cwd,encoding:"utf8"});
  assert.equal(r.status,1);assert.match(r.stderr,/Incompatible evidence metadata: start/);
 }finally{rmSync(cwd,{recursive:true,force:true});}
});

test("loopback capture releases every fetched response and stops fetching past its byte budget",async()=>{
 const origin="http://127.0.0.1:4173";
 let fetched=0,disposed=0,aborted=0,fulfilled=0;
 const route=(size,{status=200,length=size,fail=false,url=origin+"/x"}={})=>({
  request:()=>({url:()=>url,method:()=>"GET",headers:()=>({})}),
  fetch:async()=>{fetched++;return {status:()=>status,headers:()=>({"content-length":String(length)}),body:async()=>{if(fail)throw new Error("reset");return Buffer.alloc(size);},dispose:async()=>{disposed++;}};},
  abort:async()=>{aborted++;},fulfill:async()=>{fulfilled++;},
 });
 const net=lib.loopbackRoute(origin,{requests:16,responseBytes:10,totalBytes:20,inFlight:2});
 await net.handle(route(8));
 await net.handle(route(1,{status:302}));
 await net.handle(route(1,{length:11}));
 await net.handle(route(1,{fail:true}));
 await net.handle(route(11));
 assert.deepEqual([fetched,disposed,fulfilled,aborted],[5,5,1,4]);
 await Promise.all([net.handle(route(8)),net.handle(route(8)),net.handle(route(8))]);
 await net.handle(route(1));
 await net.handle(route(1,{url:"https://example.com/"}));
 assert.equal(disposed,fetched);
 assert.equal(net.stats.receivedBytes>20,true);
 assert.equal(fetched<10,true);
 assert.equal(net.stats.blocked,aborted);
});

test("readiness is judged per command, without a shell",()=>{
 const cli=join(dirname(fileURLToPath(import.meta.url)),"check.ts");
 const run=(...args)=>spawnSync(process.execPath,[cli,...args],{encoding:"utf8",env:{...process.env,PATH:"",Path:""}});
 const ready=run("easing");
 assert.equal(ready.status,0,ready.stderr);assert.match(ready.stdout,/easing\.ts: ready/);
 const missing=run("frames");
 assert.equal(missing.status,1);assert.match(missing.stdout,/frames\.ts: missing ffmpeg, ffprobe/);
 assert.doesNotMatch(missing.stdout,/pngjs|playwright/);
 assert.match(run("nonsense").stderr,/Unknown command/);
});
