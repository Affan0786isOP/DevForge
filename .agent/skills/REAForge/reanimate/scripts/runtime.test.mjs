import test from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, mkdirSync, symlinkSync, rmSync, writeFileSync, realpathSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, dirname } from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { parseArgs, number, parseRect, requireRect, outputDir, validateSeries, listFrames, frameBudget } from "./lib.ts";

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
