import assert from "node:assert/strict";
import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
import path from "node:path";
import { chromium } from "playwright";

const root = process.cwd();
const html = `<!doctype html><meta charset="utf-8"><script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js","three/webgpu":"/node_modules/three/build/three.webgpu.js","three/tsl":"/node_modules/three/build/three.tsl.js","three/addons/":"/node_modules/three/examples/jsm/"}}</script><canvas id="canvas" width="64" height="64"></canvas><div id="fallback">Scene fallback</div>`;
const server = createServer(async (req, res) => {
  if (req.url === "/") { res.setHeader("Content-Type", "text/html"); res.end(html); return; }
  const file = path.resolve(root, "." + new URL(req.url, "http://localhost").pathname);
  if (!file.startsWith(path.join(root, "node_modules", "three") + path.sep)) { res.writeHead(404).end(); return; }
  try { res.setHeader("Content-Type", "text/javascript"); res.end(await readFile(file)); }
  catch { res.writeHead(404).end(); }
});
await new Promise(resolve => server.listen(0, "127.0.0.1", resolve));
let browser;
try {
  browser = await chromium.launch({args:["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"]});
  const page = await browser.newPage();
  await page.goto("http://127.0.0.1:" + server.address().port);
  const result = await page.evaluate(async () => {
    const THREE = await import("three");
    const { GLTFLoader } = await import("three/addons/loaders/GLTFLoader.js");
    const canvas = document.getElementById("canvas");
    const renderer = new THREE.WebGLRenderer({canvas, preserveDrawingBuffer:true});
    renderer.setSize(64,64,false);
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(45,1,0.1,100);
    camera.position.z = 4;
    const geo = new THREE.BoxGeometry();
    const mat = new THREE.MeshBasicMaterial({color:0xff0000});
    const cube = new THREE.Mesh(geo, mat);
    scene.add(cube);
    renderer.render(scene,camera);
    const gl=renderer.getContext(), pixel=new Uint8Array(4);
    gl.readPixels(32,32,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel);
    const ray = new THREE.Raycaster();
    ray.setFromCamera(new THREE.Vector2(0,0),camera);
    const hits=ray.intersectObject(cube).length;
    const mixer=new THREE.AnimationMixer(cube);
    const clip=new THREE.AnimationClip("move",1,[new THREE.NumberKeyframeTrack(".position[x]",[0,1],[0,1])]);
    mixer.clipAction(clip).play(); mixer.update(0.5);
    const animated=cube.position.x;
    const asset=await new GLTFLoader().parseAsync(JSON.stringify({asset:{version:"2.0"},scene:0,scenes:[{nodes:[0]}],nodes:[{name:"NativeFixture"}]}),"");
    const loaded=asset.scene.getObjectByName("NativeFixture") !== undefined;
    renderer.setSize(80,40,false);camera.aspect=2;camera.updateProjectionMatrix();
    renderer.render(scene,camera);
    const resized=canvas.width===80&&canvas.height===40;
    mixer.stopAllAction();mixer.uncacheRoot(cube);scene.remove(cube);geo.dispose();mat.dispose();
    const disposed=renderer.info.memory.geometries===0;
    renderer.dispose();
    // Exercise remount with a new renderer and context, without claiming real-device performance.
    const second = new THREE.WebGLRenderer({canvas:document.createElement("canvas")});
    second.setSize(16,16,false);second.render(new THREE.Scene(),camera);second.dispose();
    return {pixel:Array.from(pixel),hits,animated,loaded,resized,disposed,fallback:!!document.getElementById("fallback"),revision:THREE.REVISION};
  });
  assert.ok(result.pixel[0]>100&&result.pixel[1]<50,JSON.stringify(result));
  assert.ok(result.hits>0&&result.animated>0&&result.loaded&&result.resized&&result.disposed&&result.fallback,JSON.stringify(result));
  console.log("WebGL smoke:",result);
  const gpu=await page.evaluate(async()=>{
    if(!navigator.gpu || !(await navigator.gpu.requestAdapter())) return {skipped:"No supported WebGPU adapter"};
    const THREE=await import("three/webgpu");
    const {color}=await import("three/tsl");
    const canvas=document.createElement("canvas");
    const renderer=new THREE.WebGPURenderer({canvas});
    await renderer.init();
    renderer.setSize(32,32,false);
    const scene=new THREE.Scene(),camera=new THREE.PerspectiveCamera(45,1,0.1,10);
    camera.position.z=3;
    const geo=new THREE.BoxGeometry(),mat=new THREE.MeshBasicNodeMaterial();
    mat.colorNode=color(0xff0000);
    scene.add(new THREE.Mesh(geo,mat));renderer.render(scene,camera);
    const backend=renderer.backend?.isWebGPUBackend===true;
    geo.dispose();mat.dispose();renderer.dispose();
    return {backend};
  });
  if(gpu.skipped) console.log("WebGPU smoke SKIPPED:",gpu.skipped);
  else {assert.equal(gpu.backend,true,"Expected actual WebGPU backend");console.log("WebGPU TSL smoke:",gpu);}
} finally {
  if(browser) await browser.close();
  await new Promise(resolve=>server.close(resolve));
}
