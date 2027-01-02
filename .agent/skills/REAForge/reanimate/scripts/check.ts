// Read-only readiness report per helper command. Downloads and installs nothing.
import { spawnSync } from "node:child_process";
import { requireDependency } from "./lib.ts";

const NEEDS:Record<string,string[]>={easing:[],frames:["ffmpeg","ffprobe"],sheet:["ffmpeg"],compare:["pngjs","pixelmatch"],capture:["playwright"]};
const TOOLS=["ffmpeg","ffprobe"];
const requested=process.argv.slice(2);
if(requested.includes("--help")){console.log("check.ts [easing|frames|sheet|compare|capture ...]\nAlso: installing Chromium for capture needs Node: node node_modules/playwright/cli.js install chromium");process.exit(0);}
const unknown=requested.find(name=>!Object.hasOwn(NEEDS,name));
if(unknown)throw new Error(`Unknown command: ${unknown}`);
const present=(need:string)=>{
  if(TOOLS.includes(need))return spawnSync(need,["-version"],{stdio:"ignore",windowsHide:true,timeout:15_000}).status===0;
  try{requireDependency.resolve(need);return true;}catch{return false;}
};
const major=Number(process.versions.node.split(".")[0]);
if(!process.versions.bun&&major<24)throw new Error("Node 24+ or Bun required");
for(const name of requested.length?requested:Object.keys(NEEDS)){
  const missing=NEEDS[name].filter(need=>!present(need));
  console.log(`${name}.ts: ${missing.length?`missing ${missing.join(", ")}`:"ready"}${name==="capture"&&!missing.length?" (Chromium is verified on first capture)":""}`);
  if(missing.length)process.exitCode=1;
}
