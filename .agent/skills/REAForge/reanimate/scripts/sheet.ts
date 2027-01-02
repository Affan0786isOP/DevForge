// Reanimate-style evidence contact strips. FFmpeg avoids browser launch and HTML injection.
import { join } from "node:path";
import { parseArgs, usage, required, number, frameSet, assertComparable, outputDir, run, inputFile, pngSize, pad } from "./lib.ts";
const HELP="sheet.ts filmstrip --frames dir --out .reanimate/new [--cols N --per-sheet N --width W --every N --from I --to J]\nsheet.ts compare --ref dir --clone dir [--diff dir] --out .reanimate/new [--per-sheet N --width W --every N --from I --to J]";
const a=parseArgs(process.argv.slice(2),["frames","out","cols","per-sheet","width","every","from","to","ref","clone","diff"]);
if(a.help)usage(HELP);
if(a._.length!==1||!["filmstrip","compare"].includes(a._[0]))throw new Error("Specify filmstrip or compare");
const compare=a._[0]==="compare",ref=frameSet(required(a,compare?"ref":"frames")),clone=compare?frameSet(required(a,"clone")):null;
if(clone)assertComparable(ref,clone);
if(!compare&&a.diff)throw new Error("Diff frames apply only to compare sheets");
const cols=compare?(a.diff?3:2):number(a.cols,4,1,6,true);
const per=number(a["per-sheet"],compare?4:12,1,24,true),every=number(a.every,1,1,301,true),width=number(a.width,240,64,480,true);
const from=number(a.from,0,0,ref.files.length-1,true),to=number(a.to,ref.files.length-1,from,ref.files.length-1,true);
const h=Math.max(1,Math.round(ref.height*width/ref.width));
if(h>600||cols*width*Math.ceil(per/(compare?1:cols))*h>12_000_000)throw new Error("Sheet dimensions too large");
const out=outputDir(required(a,"out"));
const selected=Array.from({length:to-from+1},(_,i)=>i+from).filter((_,i)=>i%every===0);
const manifests=[];
for(let k=0;k<selected.length;k+=per){
 const indices=selected.slice(k,k+per),inputs:string[]=[],labels:string[]=[];
 for(const i of indices){
  inputs.push(ref.files[i]);labels.push(`reference frame ${i+1}`);
  if(clone){inputs.push(clone.files[i]);labels.push(`implementation frame ${i+1}`);}
  if(a.diff){const diff=inputFile(join(required(a,"diff"),pad(i+1)+".png"),12*1024*1024),size=pngSize(diff);if(size.width!==ref.width||size.height!==ref.height)throw new Error("Diff dimensions differ; use full-frame comparison for this sheet");inputs.push(diff);labels.push(`diff frame ${i+1}`);}
 }
 // Filter inputs and dimensions are numeric or fixed; filenames are individual argv entries.
 const args=["-v","error","-nostdin","-n","-filter_complex_threads","1"];
 inputs.forEach(p=>args.push("-threads","1","-protocol_whitelist","file,pipe","-f","png_pipe","-i",p));
 const filters=inputs.map((_,i)=>`[${i}:v]scale=${width}:${h}:flags=lanczos,setsar=1[v${i}]`);
 if(inputs.length>1)filters.push(inputs.map((_,i)=>`[v${i}]`).join("")+`xstack=inputs=${inputs.length}:layout=${inputs.map((_,i)=>`${i%cols*width}_${Math.floor(i/cols)*h}`).join("|")}:fill=black[out]`);
 const dest=join(out,`sheet-${pad(manifests.length+1,2)}.png`);
 args.push("-filter_complex",filters.join(";"),"-map",inputs.length>1?"[out]":"[v0]","-frames:v","1","-threads","1",dest);run("ffmpeg",args);
 manifests.push({file:`sheet-${pad(manifests.length+1,2)}.png`,columns:cols,width,height:h,labels,indices,timestampsMs:indices.map(i=>ref.meta.timestampsMs[i]),...(clone&&{cloneTimestampsMs:indices.map(i=>clone.meta.timestampsMs[i])})});
}
const {writeJson}=await import("./lib.ts");
const source=(meta:any)=>({intervalMs:meta.sourceIntervalMs??null,timestampsMs:meta.sourceTimestampsMs??null});
writeJson(join(out,"sheets.json"),{sheets:manifests,sourceTiming:{reference:source(ref.meta),...(clone&&{implementation:source(clone.meta)})},note:"Labels and timestamps are in this manifest in row-major order; no frame alignment/resizing except thumbnail scaling."});
console.log(JSON.stringify(manifests,null,2));
