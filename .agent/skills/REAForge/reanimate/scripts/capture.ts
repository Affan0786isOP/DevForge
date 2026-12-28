// Scoped DOM/WAAPI observation, adapted from Reanimate's capture and track design (MIT).
// The bundled fallback observes trusted, authorized local fixtures; remote references must use native tools or supplied recordings.
import { mkdirSync, writeFileSync } from "node:fs";
import { join, isAbsolute } from "node:path";
import { parseArgs, required, number, parseRect, requireRect, parseSize, frameBudget, outputDir, requireDependency, pad, usage, writeJson, inputFile } from "./lib.ts";
const HELP="capture.ts --url http://127.0.0.1:PORT/path --authorize-origin http://127.0.0.1:PORT --clip x,y,w,h --out .reanimate/new [--viewport WxH --trigger load|none|hover|click|scroll --target CSS --track CSS, CSS --duration MS --fps N --color-scheme light|dark --reduced-motion no-preference|reduce --chromium /path]";
const a=parseArgs(process.argv.slice(2),["url","authorize-origin","clip","out","viewport","trigger","target","track","duration","fps","chromium","color-scheme","reduced-motion","scroll-by","wait-before"]);
if(a.help)usage(HELP);
if(a._.length)throw new Error("Unexpected positional argument");
const url=new URL(required(a,"url")),origin=required(a,"authorize-origin");
if(url.protocol!=="http:"||!["127.0.0.1","[::1]"].includes(url.hostname)||!url.port||url.username||url.password||url.search||url.hash||url.origin!==origin)
 throw new Error("Explicitly authorized HTTP loopback origin with a non-default port and no credentials/query/fragment required");
const clip=parseRect(required(a,"clip"))!,viewport=parseSize(a.viewport);
requireRect(clip,viewport.width,viewport.height);
const trigger=String(a.trigger??"none");
if(!["load","none","hover","click","scroll"].includes(trigger))throw new Error("Unsupported trigger");
const target=a.target===undefined?undefined:required(a,"target");
if((trigger==="hover"||trigger==="click")&&!target)throw new Error("Interaction requires an explicit target selector");
const selectors=String(a.track??target??"").split(",").map(s=>s.trim()).filter(Boolean);
if(selectors.length>16||selectors.some(s=>s.length>180)||target&&target.length>180)throw new Error("Too many or oversized selectors");
const fps=number(a.fps,25,1,30,true),duration=number(a.duration,3000,100,10000,true);
const interval=1000/fps,count=Math.floor(duration/interval)+1;
frameBudget(count,clip.width,clip.height);
const scheme=String(a["color-scheme"]??"light"),reduced=String(a["reduced-motion"]??"no-preference");
if(!["light","dark"].includes(scheme)||!["no-preference","reduce"].includes(reduced))throw new Error("Invalid media settings");
const scroll=number(a["scroll-by"],600,-5000,5000,true),wait=number(a["wait-before"],trigger==="load"?0:200,0,2000,true);
let executablePath:string|undefined;
if(a.chromium!==undefined){executablePath=required(a,"chromium");if(!isAbsolute(executablePath))throw new Error("Chromium executable must be an explicit absolute path");inputFile(executablePath,1_000_000_000);}
const {chromium}=requireDependency("playwright");
const out=outputDir(required(a,"out")),frames=join(out,"frames");mkdirSync(frames,{mode:0o700});
let browser:any,context:any,timer:any;
const now=()=>performance.now(),sleep=(ms:number)=>new Promise(resolve=>setTimeout(resolve,Math.max(0,ms)));
const actual:number[]=[],samples:any[]=[],observed:any[]=[];
let blocked=0,failed=false,requests=0,receivedBytes=0;
try{
 browser=await chromium.launch({headless:true,chromiumSandbox:true,executablePath,timeout:15_000});
 timer=setTimeout(()=>{failed=true;void browser.close().catch(()=>{});},90_000);timer.unref?.();
 context=await browser.newContext({viewport,deviceScaleFactor:1,colorScheme:scheme,reducedMotion:reduced,serviceWorkers:"block",acceptDownloads:false,permissions:[],bypassCSP:false,ignoreHTTPSErrors:false});
 await context.route("**/*",async(route:any)=>{
  const request=route.request();
  const u=new URL(request.url());
  if(++requests>128||u.origin!==origin||u.username||u.password||!["GET","HEAD"].includes(request.method())){blocked++;await route.abort();return;}
  // Do not follow redirects or forward authentication/cookie headers. Route interception is defense-in-depth,
  // not a security sandbox or permission to visit unknown/untrusted content.
  const headers={...request.headers()};delete headers.authorization;delete headers.cookie;delete headers["proxy-authorization"];
  try{const response=await route.fetch({headers,maxRedirects:0,timeout:10_000});
      if(response.status()>=300&&response.status()<400){blocked++;await route.abort();return;}
      const responseHeaders={...response.headers()};delete responseHeaders["set-cookie"];
      const length=Number(responseHeaders["content-length"]??0);
      if(length>8*1024*1024){blocked++;await route.abort();return;}
      const body=await response.body();receivedBytes+=body.length;
      if(body.length>8*1024*1024||receivedBytes>32*1024*1024){blocked++;await route.abort();return;}
      delete responseHeaders["content-length"];delete responseHeaders["content-encoding"];
      await route.fulfill({response,headers:responseHeaders,body});
  }catch{blocked++;await route.abort().catch(()=>{});}
 });
 if(typeof context.routeWebSocket!=="function")throw new Error("Browser runtime lacks WebSocket interception");
 await context.routeWebSocket("**/*",(ws:any)=>{blocked++;ws.close();});
 let page=await context.newPage();
 context.on("page",(p:any)=>{if(p!==page){blocked++;void p.close().catch(()=>{});}});
 page.setDefaultTimeout(5000);
 // Avoid file chooser/downloads and extra navigation; only authorized origin is observed.
 page.on("download",(d:any)=>{blocked++;void d.cancel().catch(()=>{});});
 const response=await page.goto(url.href,{waitUntil:"domcontentloaded",timeout:15_000});
 if(!response||!response.ok()||page.url()!==url.href)throw new Error("Local fixture navigation failed or changed the approved URL");
 if(wait)await sleep(wait);
 const verifyPage=()=>{if(failed||page.isClosed()||page.url()!==url.href)throw new Error("Capture aborted or navigated away from authorized target");};
 const observe=async()=>{
  // Only geometry, selected motion properties, and bounded numeric WAAPI metadata. No DOM text,
  // titles, raw keyframes, source/asset URL, cookies, storage, or arbitrary input scripts.
  return page.evaluate((sels:string[])=>{
   const round=(n:number)=>Number.isFinite(n)?Math.round(n*1000)/1000:null;
   const els=Object.create(null),animations:any[]=[];
   for(const s of sels){
    const e=document.querySelector(s);
    if(!e){els[s]=null;continue;}
    const r=e.getBoundingClientRect(),style=getComputedStyle(e);
    const transform=style.transform;
    els[s]={x:round(r.x),y:round(r.y),w:round(r.width),h:round(r.height),opacity:round(Number(style.opacity)),transform:/^(none|matrix(3d)?\([\d.,+\-eE ]+\))$/.test(transform)?transform:"unsupported"};
    for(const an of e.getAnimations().slice(0,12)){
      const timing=an.effect?.getComputedTiming();
      if(!timing)continue;
      animations.push({selector:s,kind:an.constructor.name==="CSSAnimation"?"CSSAnimation":an.constructor.name==="CSSTransition"?"CSSTransition":"Animation",duration:typeof timing.duration==="number"?round(timing.duration):null,delay:round(timing.delay),endDelay:round(timing.endDelay),iterations:round(timing.iterations),progress:timing.progress===null?null:round(timing.progress),playState:an.playState});
    }
   }
   return {els,animations,scrollY:round(scrollY)};
  },selectors);
 };
 let t0=now(),triggerTimestampMs:number|null=trigger==="none"?0:null;
 for(let i=0;i<count;i++){
  if(i===1&&["hover","click","scroll"].includes(trigger)){
    await sleep(t0+interval-now()); // trigger scheduled after the first baseline; lateness remains visible
    triggerTimestampMs=now()-t0;
    if(trigger==="scroll")await page.mouse.wheel(0,scroll);
    else {
      const locator=page.locator(target).first();
      const box=await locator.boundingBox();
      if(!box||box.x<0||box.y<0||box.x+box.width>viewport.width||box.y+box.height>viewport.height)throw new Error("Target is not fully in viewport");
      if(trigger==="hover")await page.mouse.move(box.x+box.width/2,box.y+box.height/2);
      else await page.mouse.click(box.x+box.width/2,box.y+box.height/2);
    }
  }
  await sleep(t0+i*interval-now());verifyPage();
  const t=now()-t0, record=await observe();
  // Real wall-clock estimate is midpoint of browser sampling; screenshot is next, no virtual clock.
  const image=await page.screenshot({clip,animations:"allow",caret:"hide",timeout:5000});
  const timestamp=(t+now()-t0)/2;
  actual.push(timestamp);samples.push({t:timestamp,els:record.els,scrollY:record.scrollY});
  observed.push(...record.animations.slice(0,64));
  writeFileSync(join(frames,pad(i+1)+".png"),image,{flag:"wx",mode:0o600});verifyPage();
 }
 if(blocked)throw new Error("Out-of-scope requests or windows were blocked; evidence incomplete, do not treat as a successful capture");
 const meta={schema:1,source:"browser",fps,count:actual.length,width:clip.width,height:clip.height,viewport,clip,trigger,triggerFrame:["hover","click","scroll"].includes(trigger)?2:1,triggerTimestampMs,duration,clock:"real",scrollBy:trigger==="scroll"?scroll:null,waitBefore:wait,colorScheme:scheme,reducedMotion:reduced,timestampsMs:actual,note:"Approximate wall-clock midpoint of each sample and screenshot, no virtual clock or guaranteed cadence. Load observation begins after DOMContentLoaded; use recording for earlier frames."};
 writeJson(join(out,"frames.json"),meta);
 writeJson(join(out,"track.json"),{selectors,samples,note:"Real-time sampled geometry and selected computed motion properties, not source code"});
 writeJson(join(out,"inspect.json"),{animations:observed.slice(0,256),captureTruncated:observed.length>256,note:"Bounded numeric animation metadata only"});
 writeJson(join(out,"capture.json"),{...meta,origin,note:meta.note});
 console.log(JSON.stringify({frames:actual.length,clock:"real",limitations:meta.note}));
}finally{
 if(timer)clearTimeout(timer);
 if(context)await context.close().catch(()=>{});
 if(browser)await browser.close().catch(()=>{});
}
