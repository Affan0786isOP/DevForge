// DevForge adaptation of Reanimate's CLI and evidence helpers. Node 24+ or Bun.
import { mkdirSync, existsSync, readdirSync, readFileSync, writeFileSync, lstatSync, realpathSync } from "node:fs";
import { join, resolve, relative, sep, dirname } from "node:path";
import { spawnSync } from "node:child_process";
import { createRequire } from "node:module";

export const requireDependency = createRequire(import.meta.url);
export const FRAME_LIMIT = 301, PIXEL_LIMIT = 1920 * 1080, SET_PIXEL_LIMIT = 120_000_000;
export const TIME_LIMIT_SECONDS = 20;
export const pad = (n: number, w = 4) => String(n).padStart(w, "0");
export const abs = (p: string) => resolve(p);
export function usage(s: string): never { console.log(s.trim()); process.exit(0); }

export function parseArgs(argv: string[], allowed: string[], switches: string[] = []): Record<string, any> {
  const out: Record<string, any> = { _: [] };
  for (let i=0;i<argv.length;i++) {
    const a=argv[i];
    if (!a.startsWith("--")) { out._.push(a); continue; }
    const eq=a.indexOf("="), key=a.slice(2,eq<0?undefined:eq);
    if (!allowed.includes(key) && key!=="help") throw new Error(`Unsupported option --${key}`);
    if (Object.hasOwn(out,key)) throw new Error(`Duplicate option --${key}`);
    if (switches.includes(key)||key==="help") {
      if (eq>=0) throw new Error(`--${key} takes no value`);
      out[key]=true; continue;
    }
    const val=eq>=0?a.slice(eq+1):argv[++i];
    if (val===undefined||val===""||val.startsWith("--")) throw new Error(`Missing value for --${key}`);
    out[key]=val;
  }
  return out;
}
export function required(a: Record<string,any>, name: string): string {
  if (typeof a[name]!=="string"||!a[name].trim()) throw new Error(`--${name} is required`);
  return a[name];
}
export function number(v: unknown, fallback: number, min: number, max: number, integer=false): number {
  const n=v===undefined?fallback: Number(v);
  if ((v!==undefined&&typeof v!=="string"&&typeof v!=="number")||!Number.isFinite(n)||n<min||n>max||(integer&&!Number.isInteger(n)))
    throw new Error(`Expected ${integer?"integer":"number"} in [${min}, ${max}]`);
  return n;
}
export function parseTime(v: unknown, fallback: number) {
  if(v===undefined)return fallback;
  const s=String(v).trim();
  let t: number;
  if(/^\d+(\.\d+)?ms$/.test(s))t=Number(s.slice(0,-2))/1000;
  else if(/^\d+:\d{1,2}(\.\d+)?$/.test(s)){const [m,sec]=s.split(":").map(Number);if(sec>=60)throw new Error("bad time"); t=m*60+sec;}
  else if(/^\d+(\.\d+)?s?$/.test(s))t=Number(s.replace(/s$/,""));
  else throw new Error("Invalid non-negative time");
  if(!Number.isFinite(t)||t>86_400)throw new Error("Time outside supported range");
  return t;
}
export type Rect={x:number,y:number,width:number,height:number};
export function parseRect(v: any): Rect | undefined {
  if(v===undefined)return;
  if(!/^\d+,\d+,\d+,\d+$/.test(String(v)))throw new Error("Expected non-negative integer x,y,w,h");
  const [x,y,width,height]=String(v).split(",").map(Number);
  if(width<1||height<1||width*height>PIXEL_LIMIT||[x,y,width,height].some(n=>!Number.isSafeInteger(n)))throw new Error("Invalid rectangle");
  return {x,y,width,height};
}
export function requireRect(r: Rect, width:number, height:number) {
  if(r.x+r.width>width||r.y+r.height>height)throw new Error("Rectangle outside frame/viewport");
}
export function parseSize(v:any) {
  const m=String(v??"1280x720").match(/^(\d+)x(\d+)$/);
  if(!m)throw new Error("Expected WxH");
  return {width:number(m[1],1280,64,1920,true),height:number(m[2],720,64,1080,true)};
}
export function frameBudget(count:number,width:number,height:number) {
  if(!Number.isInteger(count)||count<1||count>FRAME_LIMIT||!Number.isInteger(width)||!Number.isInteger(height)||width<1||height<1||width*height>PIXEL_LIMIT||count*width*height>SET_PIXEL_LIMIT)
    throw new Error("Frame count or decoded-pixel budget exceeded");
}
export function inputFile(p:string, maxBytes=512*1024*1024):string {
  const x=resolve(p), st=lstatSync(x);
  if(!st.isFile()||st.isSymbolicLink()||st.size<1||st.size>maxBytes)throw new Error("Expected a bounded regular input file");
  return x;
}
export function readJson<T=any>(p:string):T { return JSON.parse(readFileSync(inputFile(p,8*1024*1024),"utf8")); }
export function writeJson(p:string,v:any):void {writeFileSync(p,JSON.stringify(v,null,2)+"\n",{flag:"wx",mode:0o600});}
// Fail closed rather than overwrite any output, or follow a symlink in .reanimate.
export function outputDir(p:string):string {
  const cwd=realpathSync(process.cwd()), dest=resolve(cwd,p), base=join(cwd,".reanimate"), rel=relative(base,dest);
  if(!rel||rel===".."||rel.startsWith(".."+sep)||resolve(base,rel)!==dest)throw new Error("Output must be a fresh child directory of project .reanimate");
  const parts=relative(cwd,dest).split(sep); let cur=cwd;
  for(let i=0;i<parts.length;i++){
    cur=join(cur,parts[i]);
    if(existsSync(cur)){
      const s=lstatSync(cur);
      if(s.isSymbolicLink()||!s.isDirectory()||i===parts.length-1)throw new Error("Output exists or has an unsafe path");
    } else mkdirSync(cur,{mode:0o700});
  }
  return dest;
}
export function run(tool:string,args:string[],timeout=60_000):string {
  const r=spawnSync(tool,args,{encoding:"utf8",maxBuffer:8<<20,timeout,windowsHide:true});
  if(r.error||r.status!==0)throw new Error(`${tool} failed or unavailable (status ${r.status??"none"}); inspect installation/input and retry`);
  return r.stdout;
}
export function listFrames(dir:string):string[] {
  const p=resolve(dir);
  if(!lstatSync(p).isDirectory())throw new Error("Expected frame directory");
  const files=readdirSync(p).filter(f=>/\.png$/i.test(f)).sort();
  if(files.length<1||files.length>FRAME_LIMIT)throw new Error("Invalid frame count");
  if(!files.every((f,i)=>f===pad(i+1)+".png"))throw new Error("Frames must be contiguous 1-based NNNN.png");
  return files.map(f=>inputFile(join(p,f),12*1024*1024));
}
export function pngSize(p:string) {
  const b=readFileSync(inputFile(p,12*1024*1024));
  if(b.length<24||b.subarray(0,8).toString("hex")!=="89504e470d0a1a0a"||b.subarray(12,16).toString()!=="IHDR")throw new Error("Invalid PNG");
  const width=b.readUInt32BE(16),height=b.readUInt32BE(20);
  frameBudget(1,width,height);
  return {width,height};
}
export function frameSet(dir:string) {
  const files=listFrames(dir), size=pngSize(files[0]);
  frameBudget(files.length,size.width,size.height);
  for(const p of files){const s=pngSize(p);if(s.width!==size.width||s.height!==size.height)throw new Error("Inconsistent frame size");}
  const p=[join(resolve(dir),"frames.json"),join(resolve(dir),"..","frames.json")].find(x=>existsSync(x));
  if(!p)throw new Error("Missing frames.json provenance");
  const meta=readJson(p);
  if(typeof meta.fps!=="number"||meta.fps<1||meta.fps>60||!Number.isFinite(meta.fps)||meta.count!==files.length)throw new Error("Invalid frame metadata or count");
  if(meta.schema!==1||!["browser","media"].includes(meta.source)||meta.width!==size.width||meta.height!==size.height)throw new Error("Unsupported or invalid frame metadata");
  {
    const t=meta.timestampsMs;
    if(!Array.isArray(t)||t.length!==files.length||t.some((n:any,i:number)=>typeof n!=="number"||!Number.isFinite(n)||n<0||(i&&n<=t[i-1])))throw new Error("Invalid frame timestamps");
    if(meta.source==="media"&&t.some((n:number,i:number)=>Math.abs(n-i*1000/meta.fps)>0.001))throw new Error("Invalid nominal media timestamps");
    if(meta.source==="browser"&&(meta.clock!=="real"||typeof meta.duration!=="number"||!Number.isFinite(meta.duration)||!meta.clip||!meta.viewport||!["load","none","hover","click","scroll"].includes(meta.trigger)||(meta.trigger!=="load"&&(typeof meta.triggerTimestampMs!=="number"||!Number.isFinite(meta.triggerTimestampMs)||meta.triggerTimestampMs<0))))throw new Error("Incomplete browser provenance");
  }
  return {files,...size,meta};
}
// Source presentation times covering [start,end] (seconds). The coarsest gap bounds what the recording can time.
// shortcut: frames a recorder duplicated into a higher rate look like real samples; decode and compare them if that matters.
export function sourceTiming(pts:number[],start:number,end:number):{timestampsMs:number[],intervalMs:number}|null {
  const t=[...new Set(pts.filter(Number.isFinite))].sort((x,y)=>x-y);
  if(!t.length)return null;
  let lo=0;while(lo+1<t.length&&t[lo+1]<=start)lo++;
  const hi=t.findIndex(x=>x>=end),span=t.slice(lo,hi<0?t.length:hi+1);
  if(span[0]>start)span.unshift(start);
  if(hi<0)span.push(end);
  const ms=(s:number)=>Math.round(s*1e6)/1e3;
  const intervalMs=Math.max(...span.slice(1).map((x,i)=>ms(x-span[i])));
  return intervalMs>0?{timestampsMs:span.map(x=>ms(x-start)),intervalMs}:null;
}
// Finest time difference two captures support, or null when a recording's source cadence is unknown.
export function timingResolutionMs(ref:any,clone:any):number|null {
  const period=1000/ref.fps;
  if(ref.source!=="media")return period;
  const source=[ref.sourceIntervalMs,clone.sourceIntervalMs];
  return source.every(v=>typeof v==="number"&&Number.isFinite(v)&&v>0)?Math.max(period,...source):null;
}
export function assertComparable(ref:{files:string[],width:number,height:number,meta:any},clone:{files:string[],width:number,height:number,meta:any}) {
  if(ref.files.length!==clone.files.length||ref.width!==clone.width||ref.height!==clone.height||ref.meta.fps!==clone.meta.fps)throw new Error("Incompatible frame counts, dimensions or frame rates; re-capture");
  for(const key of ["source","clock","viewport","trigger","triggerFrame","duration","clip","crop","start","end","colorScheme","reducedMotion","scrollBy","waitBefore"]) {
    if(JSON.stringify(ref.meta[key]??null)!==JSON.stringify(clone.meta[key]??null))throw new Error(`Incompatible evidence metadata: ${key}`);
  }
}
// Route handler for an approved loopback origin. Playwright buffers a body before its size is visible, so the byte
// limits are admission and accounting limits, not a memory cap; disposal and inFlight bound how many stay alive.
export function loopbackRoute(origin:string,limits={requests:128,responseBytes:8*1024*1024,totalBytes:32*1024*1024,inFlight:4}) {
  const stats={blocked:0,requests:0,receivedBytes:0},waiting:(()=>void)[]=[];
  let active=0;
  const block=async(route:any)=>{stats.blocked++;await route.abort().catch(()=>{});};
  const handle=async(route:any)=>{
    const request=route.request(),u=new URL(request.url());
    if(++stats.requests>limits.requests||u.origin!==origin||u.username||u.password||!["GET","HEAD"].includes(request.method()))return block(route);
    while(active>=limits.inFlight)await new Promise<void>(resolve=>waiting.push(resolve));
    active++;
    let response:any;
    try{
      if(stats.receivedBytes>limits.totalBytes)return await block(route);
      // Do not follow redirects or forward authentication/cookie headers. Route interception is defense-in-depth,
      // not a security sandbox or permission to visit unknown/untrusted content.
      const headers={...request.headers()};delete headers.authorization;delete headers.cookie;delete headers["proxy-authorization"];
      response=await route.fetch({headers,maxRedirects:0,timeout:10_000});
      if(response.status()>=300&&response.status()<400)return await block(route);
      const responseHeaders={...response.headers()};delete responseHeaders["set-cookie"];
      if(Number(responseHeaders["content-length"]??0)>limits.responseBytes)return await block(route);
      const body=await response.body();stats.receivedBytes+=body.length;
      if(body.length>limits.responseBytes||stats.receivedBytes>limits.totalBytes)return await block(route);
      delete responseHeaders["content-length"];delete responseHeaders["content-encoding"];
      await route.fulfill({response,headers:responseHeaders,body});
    }catch{await block(route);}
    finally{await response?.dispose().catch(()=>{});active--;waiting.shift()?.();}
  };
  return {handle,stats};
}
export function validateSeries(input: unknown):[number,number][] {
  if(!Array.isArray(input)||input.length<4||input.length>FRAME_LIMIT||input.some((s,i)=>!Array.isArray(s)||s.length!==2||s.some((x:any)=>typeof x!=="number"||!Number.isFinite(x)||Math.abs(x)>1e9)||(i>0&&s[0]<=input[i-1][0])))throw new Error("Expected 4..301 finite, strictly increasing timestamp/value pairs");
  return input as [number,number][];
}
