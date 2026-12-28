// Reanimate's frame and activity-curve comparison, hardened to fail on incomplete/incompatible captures.
import { join } from "node:path";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { parseArgs, required, number, parseRect, requireRect, frameSet, outputDir, requireDependency, pad, writeJson, usage } from "./lib.ts";
const HELP="compare.ts --ref <frames dir> --clone <frames dir> --out .reanimate/<new> [--threshold 0.02 --motion-threshold 0.08 --region x,y,w,h --no-diffs]";
const a=parseArgs(process.argv.slice(2),["ref","clone","out","threshold","motion-threshold","region","no-diffs"],["no-diffs"]);
if(a.help)usage(HELP);
if(a._.length)throw new Error("Unexpected positional argument");
const ref=frameSet(required(a,"ref")),clone=frameSet(required(a,"clone"));
if(ref.files.length!==clone.files.length||ref.width!==clone.width||ref.height!==clone.height||ref.meta.fps!==clone.meta.fps)throw new Error("Incompatible frame counts, dimensions or frame rates; re-capture");
for(const key of ["source","clock","viewport","trigger","triggerFrame","duration","clip","crop","start","end","colorScheme","reducedMotion","scrollBy","waitBefore"]) {
  if(JSON.stringify(ref.meta[key]??null)!==JSON.stringify(clone.meta[key]??null))throw new Error(`Incompatible evidence metadata: ${key}`);
}
const region=parseRect(a.region);
if(region)requireRect(region,ref.width,ref.height);
const fps=ref.meta.fps, n=ref.files.length;
if(n<2)throw new Error("Motion comparison requires at least two frames");
const tolerance=number(a.threshold,0.02,0,0.02),timingTolerance=number(a["motion-threshold"],0.08,0,0.08);
const out=outputDir(required(a,"out"));
const {PNG}=requireDependency("pngjs"),pixelmatch=requireDependency("pixelmatch").default;
const read=(p:string)=>{
  const img=PNG.sync.read(readFileSync(p));
  if(!region)return img;
  const crop=new PNG({width:region.width,height:region.height});
  PNG.bitblt(img,crop,region.x,region.y,region.width,region.height,0,0);return crop;
};
const mismatch=(x:any,y:any,d?:any)=>pixelmatch(x.data,y.data,d?.data,x.width,x.height,{threshold:0,includeAA:true})/(x.width*x.height);
const exactMismatch=(x:any,y:any)=>{let count=0;for(let p=0;p<x.data.length;p+=4)if(x.data[p]!==y.data[p]||x.data[p+1]!==y.data[p+1]||x.data[p+2]!==y.data[p+2]||x.data[p+3]!==y.data[p+3])count++;return count/(x.width*x.height);};
const diffDir=a["no-diffs"]?null:join(out,"diff");
if(diffDir)mkdirSync(diffDir,{mode:0o700});
const refAct=[0],cloneAct=[0],detail:any[]=[];
let prevR:any,prevC:any;
const period=1000/fps;
const timing=(meta:any,i:number)=>meta.timestampsMs[i];
for(let i=0;i<n;i++){
  const r=read(ref.files[i]),c=read(clone.files[i]);
  const diff=diffDir?new PNG({width:r.width,height:r.height}):undefined;
  const mm=exactMismatch(r,c);
  if(diff&&diffDir){mismatch(r,c,diff);writeFileSync(join(diffDir,pad(i+1)+".png"),PNG.sync.write(diff),{flag:"wx",mode:0o600});}
  detail.push({i,timingMs:timing(ref.meta,i),cloneTimingMs:timing(clone.meta,i),mismatch:mm});
  if(i){refAct.push(exactMismatch(prevR,r));cloneAct.push(exactMismatch(prevC,c));}prevR=r;prevC=c;
}
const windowOf=(act:number[],meta:any)=>{
  const indices=act.map((v,i)=>v>0.002?i:-1).filter(i=>i>=0);
  if(!indices.length)return null;
  return {startMs:timing(meta,indices[0]),endMs:timing(meta,indices.at(-1)!),peakMs:timing(meta,act.indexOf(Math.max(...act))),durationMs:timing(meta,indices.at(-1)!)-timing(meta,indices[0])};
};
const rw=windowOf(refAct,ref.meta),cw=windowOf(cloneAct,clone.meta);
const errors=rw&&cw?Object.fromEntries(Object.keys(rw).map(k=>[k,Math.abs((rw as any)[k]-(cw as any)[k])/1000])):null;
const maxSkewMs=Math.max(...detail.map(d=>Math.abs(d.timingMs-d.cloneTimingMs)));
const jitter=(meta:any)=>Math.max(...Array.from({length:n-1},(_,i)=>Math.abs(timing(meta,i+1)-timing(meta,i)-period)));
const maxJitterMs=Math.max(jitter(ref.meta),jitter(clone.meta));
const mean=detail.reduce((s,d)=>s+d.mismatch,0)/n;
const worst=Math.max(...detail.map(d=>d.mismatch));
const triggerSkewMs=ref.meta.source==="browser"&&ref.meta.trigger!=="load"?Math.abs(ref.meta.triggerTimestampMs-clone.meta.triggerTimestampMs):null;
const timingKnown=!!errors&&ref.meta.trigger!=="load"&&period/1000<=timingTolerance&&maxSkewMs<=period&&maxJitterMs<=period/2&&(triggerSkewMs===null||triggerSkewMs<=period);
const pass={pixels:mean<=tolerance&&worst<=tolerance,timing:timingKnown&&Math.max(...Object.values(errors!))<=timingTolerance};
const report={schema:1,fps,frames:n,compared:n,offset:0,meanMismatch:mean,maxMismatch:worst,thresholds:{pixel:tolerance,timingS:timingTolerance},timingResolutionMs:period,maxSkewMs,maxJitterMs,triggerSkewMs,motion:{reference:rw,clone:cw,errorSeconds:errors},timingKnown,pass,frameDetails:detail,activity:{reference:refAct,clone:cloneAct},note:"Pixel pass requires every frame and mean within the agreed threshold; timing is unverified for static/under-sampled/jittery captures. Pixel equality counts differences in every RGBA channel. Diff rendering is visual only. No alignment or resizing."};
writeJson(join(out,"report.json"),report);
writeFileSync(join(out,"report.md"),`# Motion comparison\n\n- Compared ${n}/${n} frames at nominal ${fps} fps\n- Mean RGBA pixel mismatch: ${(100*mean).toFixed(3)}%\n- Worst frame: ${(100*worst).toFixed(3)}%\n- Timing known: ${timingKnown}, timing pass: ${pass.timing}, pixel pass: ${pass.pixels}\n- Sampling interval: ${period.toFixed(2)} ms, skew ${maxSkewMs.toFixed(2)} ms, jitter ${maxJitterMs.toFixed(2)} ms\n\n${report.note}\n`,{flag:"wx",mode:0o600});
console.log(JSON.stringify({pass,meanMismatch:mean,maxMismatch:worst,timingKnown}));
if(!pass.pixels||!pass.timing)process.exitCode=2;
