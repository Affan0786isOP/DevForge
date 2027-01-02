// Bounded local-media frame extraction; adapted from Reanimate (MIT).
import { extname, join } from "node:path";
import { parseArgs, required, number, parseTime, parseRect, requireRect, outputDir, inputFile, run, frameBudget, sourceTiming, listFrames, pngSize, writeJson, usage, TIME_LIMIT_SECONDS, FRAME_LIMIT } from "./lib.ts";
const HELP="frames.ts --in <local.mp4|mov|webm|gif> --out .reanimate/<new> [--fps N --start T --end T --crop x,y,w,h --width W] [--probe]";
const a=parseArgs(process.argv.slice(2),["in","out","fps","start","end","crop","width","probe"],["probe"]);
if(a.help)usage(HELP);
if(a._.length)throw new Error("Unexpected positional argument");
const input=inputFile(required(a,"in"));
const kind=({".mp4":"mov",".mov":"mov",".webm":"matroska",".gif":"gif"} as Record<string,string>)[extname(input).toLowerCase()];
if(!kind)throw new Error("Unsupported media format");
const localArgs=["-protocol_whitelist","file,pipe","-f",kind];
const probe=JSON.parse(run("ffprobe",["-v","error",...localArgs,"-show_entries","stream=codec_type,width,height,duration,avg_frame_rate,r_frame_rate:format=duration,start_time","-of","json",input]));
const v=probe.streams?.find((s:any)=>s.codec_type==="video");
if(!v||!Number.isInteger(v.width)||!Number.isInteger(v.height)||v.width<1||v.height<1||v.width*v.height>16_777_216)throw new Error("Unsupported video dimensions");
const durationS=Number(v.duration??probe.format?.duration);
const info={width:v.width,height:v.height,durationS:Number.isFinite(durationS)?durationS:null,nominalFrameRate:v.r_frame_rate??null,averageFrameRate:v.avg_frame_rate??null};
if(a.probe){console.log(JSON.stringify(info,null,2));process.exit(0);}
const fps=number(a.fps,10,1,30,true),start=parseTime(a.start,0);
const end=parseTime(a.end,Number.isFinite(durationS)?Math.min(durationS,start+TIME_LIMIT_SECONDS):start+TIME_LIMIT_SECONDS);
if(end<=start||end-start>TIME_LIMIT_SECONDS||(Number.isFinite(durationS)&&end>durationS+0.1))throw new Error("Select a positive interval no longer than 20 seconds within the recording");
const crop=parseRect(a.crop),w0=crop?.width??v.width,h0=crop?.height??v.height;
if(crop)requireRect(crop,v.width,v.height);
const width=number(a.width,w0,1,1920,true),height=width===w0?h0:Math.round(h0*width/w0);
if(width>w0)throw new Error("Upscaling is unsupported");
const expected=Math.ceil((end-start)*fps);
frameBudget(expected,width,height);
// Presentation times are read before resampling; ffmpeg's -ss is relative to the container start time.
const offset=Number(probe.format?.start_time)||0;
let source:ReturnType<typeof sourceTiming>=null;
try{
 const pts=run("ffprobe",["-v","error",...localArgs,"-select_streams","v:0","-read_intervals",`${offset+start}%${offset+end+TIME_LIMIT_SECONDS}`,"-show_entries","packet=pts_time","-of","csv=p=0",input]);
 source=sourceTiming(pts.split("\n").map(line=>parseFloat(line)-offset),start,end);
}catch{/* Unreadable timing leaves timing unknown; frames are still usable for appearance. */}
// Keep preroll until the fps filter samples time zero, including the frame spanning the seek.
const out=outputDir(required(a,"out")),filters=[`fps=${fps}:start_time=0:round=up`];
if(crop)filters.push(`crop=${crop.width}:${crop.height}:${crop.x}:${crop.y}:exact=1`);
if(width!==w0)filters.push(`scale=${width}:${height}`);
run("ffmpeg",["-hide_banner","-v","error","-nostdin","-n","-threads","1","-noaccurate_seek","-ss",String(start),...localArgs,"-i",input,"-t",String(end-start),"-map","0:v:0","-an","-sn","-dn","-vf",filters.join(","),"-threads","1","-frames:v",String(Math.min(FRAME_LIMIT,expected)),join(out,"%04d.png")]);
const files=listFrames(out),size=pngSize(files[0]);frameBudget(files.length,size.width,size.height);
if(Math.abs(files.length-expected)>1)throw new Error("Extraction ended early; inspect the recording before using frames");
const meta={schema:1,source:"media",fps,count:files.length,start,end,crop:crop??null,width:size.width,height:size.height,timestampsMs:files.map((_,i)=>i*1000/fps),sourceIntervalMs:source?.intervalMs??null,sourceTimestampsMs:source?.timestampsMs??null,note:"Frames and timestampsMs are an FFmpeg resampling grid for visual comparison. Timing is only as fine as sourceIntervalMs; sourceTimestampsMs are the source presentation times."};
writeJson(join(out,"frames.json"),meta);
console.log(JSON.stringify(meta,null,2));
