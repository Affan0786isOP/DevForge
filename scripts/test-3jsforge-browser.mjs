import assert from "node:assert/strict";
import { createServer } from "node:http";
import { readdir, readFile } from "node:fs/promises";
import path from "node:path";
import { chromium } from "playwright";

const root = process.cwd();
const references = path.resolve(process.argv[2] ?? ".agent/skills/3JSForge");

async function markdownFiles(directory) {
  const entries = await readdir(directory, { withFileTypes: true });
  const files = await Promise.all(entries.map((entry) => {
    const file = path.join(directory, entry.name);
    if (entry.isDirectory()) return markdownFiles(file);
    return entry.isFile() && file.endsWith(".md") ? [file] : [];
  }));
  return files.flat();
}

function blocks(markdown, languages) {
  const fence = new RegExp("^" + String.fromCharCode(96).repeat(3) + "(?:" + languages
    + ")\\s*\\n([\\s\\S]*?)^" + String.fromCharCode(96).repeat(3) + "\\s*$", "gm");
  return [...markdown.matchAll(fence)].map((match) => match[1]);
}

let checkedImports = 0;
for (const file of await markdownFiles(references)) {
  const markdown = await readFile(file, "utf8");
  for (const code of blocks(markdown, "js|javascript|mjs|ts|typescript")) {
    // Reference snippets can depend on surrounding code. Resolve their static Three.js
    // imports independently so placeholders and repeated bindings remain valid.
    const imports = code.matchAll(/^\s*import\s+([\w*$,\s{}]+?)\s+from\s+["'](three(?:\/[^"']+)?)["']/gm);
    for (const [, bindings, specifier] of imports) {
      const label = path.relative(references, file) + " imports " + specifier;
      let exports;
      try {
        exports = await import(specifier);
      } catch (error) {
        throw new Error(label + ": " + error.message, { cause: error });
      }
      const named = bindings.match(/\{([^}]*)\}/);
      if (named) {
        for (const binding of named[1].split(",").map((name) => name.trim()).filter(Boolean)) {
          const exported = binding.split(/\s+as\s+/)[0];
          assert.ok(Object.hasOwn(exports, exported), label + ": missing export " + exported);
        }
      }
      if (/^\s*[\w$]/.test(bindings)) {
        assert.ok(Object.hasOwn(exports, "default"), label + ": missing default export");
      }
      checkedImports++;
    }
  }
}
assert.ok(checkedImports > 0, "No Three.js reference imports were checked");
console.log("Resolved Three.js reference imports:", checkedImports);

const accessible = await readFile(path.join(references, "references/accessible-webgl-scene.md"), "utf8");
const [previewHtml] = blocks(accessible, "html");
const [previewJs] = blocks(accessible, "javascript");
assert.ok(previewHtml && previewJs, "Accessible scene example is incomplete");
const loaders = await readFile(path.join(references, "loaders/references/native-api.md"), "utf8");
const disposal = blocks(loaders, "javascript").find((code) => code.startsWith("function disposeSubtree("));
assert.ok(disposal, "The subtree disposal example is missing");

const html = `<!doctype html><meta charset="utf-8"><script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js","three/webgpu":"/node_modules/three/build/three.webgpu.js","three/tsl":"/node_modules/three/build/three.tsl.js","three/addons/":"/node_modules/three/examples/jsm/"}}</script><canvas id="canvas" width="64" height="64"></canvas><div id="fallback">Scene fallback</div>`;
const server = createServer(async (req, res) => {
  if (req.url === "/preview") {
    res.setHeader("Content-Type", "text/html");
    res.end(html + previewHtml + '<script type="module" src="/preview.mjs"></script>');
    return;
  }
  if (req.url === "/preview.mjs") {
    res.setHeader("Content-Type", "text/javascript");
    res.end(previewJs);
    return;
  }
  if (req.url === "/") { res.setHeader("Content-Type", "text/html"); res.end(html); return; }
  const file = path.resolve(root, "." + new URL(req.url, "http://localhost").pathname);
  if (!file.startsWith(path.join(root, "node_modules", "three") + path.sep)) { res.writeHead(404).end(); return; }
  try { res.setHeader("Content-Type", "text/javascript"); res.end(await readFile(file)); }
  catch { res.writeHead(404).end(); }
});
await new Promise(resolve => server.listen(0, "127.0.0.1", resolve));
let browser;
try {
  browser = await chromium.launch({ args: [
    "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
    "--enable-unsafe-webgpu", "--use-webgpu-adapter=swiftshader",
  ] });
  const page = await browser.newPage();
  const origin = "http://127.0.0.1:" + server.address().port;
  await page.goto(origin);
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
  const memory = await page.evaluate(async (source) => {
    const THREE = await import("three");
    const disposeSubtree = new Function(source + "; return disposeSubtree;")();
    const renderer = new THREE.WebGLRenderer();
    renderer.setSize(16, 16);
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(45, 1, 0.1, 10);
    camera.position.z = 3;
    const counters = () => ({ ...renderer.info.memory });
    const baseline = counters();

    async function exercise(name, root, bitmap) {
      scene.add(root);
      renderer.render(scene, camera);
      const allocated = counters();
      disposeSubtree(root, () => true);
      return { name, allocated, after: counters(), closed: !bitmap || bitmap.width === 0 };
    }

    const geometry = new THREE.BoxGeometry();
    const vertices = geometry.attributes.position.count;
    const weights = new Float32Array(vertices * 4);
    for (let vertex = 0; vertex < vertices; vertex++) weights[vertex * 4] = 1;
    geometry.setAttribute("skinIndex", new THREE.Uint16BufferAttribute(new Uint16Array(vertices * 4), 4));
    geometry.setAttribute("skinWeight", new THREE.Float32BufferAttribute(weights, 4));
    const skinned = new THREE.SkinnedMesh(geometry, new THREE.MeshBasicMaterial());
    const bone = new THREE.Bone();
    skinned.add(bone);
    skinned.bind(new THREE.Skeleton([bone]));

    const bitmap = await createImageBitmap(new ImageData(2, 2));
    const map = new THREE.Texture(bitmap);
    map.needsUpdate = true;
    const material = new THREE.ShaderMaterial({
      uniforms: { maps: { value: [map] } },
      fragmentShader: "uniform sampler2D maps[1]; void main() { gl_FragColor = texture2D(maps[0], vec2(0.5)); }",
    });
    const multiMaterial = new THREE.Mesh(new THREE.BoxGeometry(),
      [material, ...Array.from({ length: 5 }, () => new THREE.MeshBasicMaterial())]);
    const cases = [
      await exercise("skinned", skinned),
      await exercise("shader uniform, multi-material and bitmap", multiMaterial, bitmap),
    ];
    renderer.dispose();
    return { baseline, cases };
  }, disposal);
  for (const sample of memory.cases) {
    assert.ok(sample.allocated.textures > memory.baseline.textures, sample.name);
    assert.deepEqual(sample.after, memory.baseline, sample.name);
    assert.ok(sample.closed, sample.name + ": bitmap should be closed");
  }
  console.log("Reference disposal:", memory);

  const preview = await browser.newPage({ reducedMotion: "reduce" });
  await preview.goto(origin + "/preview");
  const canvas = preview.locator("#preview canvas");
  const pause = preview.getByRole("button", { name: "Pause rotation" });
  const turn = preview.getByRole("button", { name: "Turn cube 15 degrees" });
  assert.equal(await pause.isDisabled(), true);
  const still = await canvas.screenshot();
  await preview.evaluate(() => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done))));
  assert.deepEqual(await canvas.screenshot(), still, "Reduced motion should hold the same pose");
  await turn.press("Enter");
  assert.notDeepEqual(await canvas.screenshot(), still, "Keyboard should turn the cube");
  await preview.emulateMedia({ reducedMotion: "no-preference" });
  await pause.and(preview.locator(":enabled")).waitFor();
  await pause.press("Space");
  assert.equal(await pause.getAttribute("aria-pressed"), "true");
  await canvas.evaluate((element) => {
    const ext = element.getContext("webgl2").getExtension("WEBGL_lose_context");
    if (!ext) throw new Error("WEBGL_lose_context is unavailable");
    element.addEventListener("webglcontextlost", () => setTimeout(() => ext.restoreContext(), 100), { once: true });
    ext.loseContext();
  });
  const status = preview.getByRole("status");
  await status.getByText("3D preview interrupted.", { exact: false }).waitFor();
  await canvas.waitFor({ state: "visible" });
  assert.equal(await pause.getAttribute("aria-pressed"), "true");
  console.log("Reference scene passed reduced motion, keyboard, context loss and restoration");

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
  if (gpu.skipped && !process.env.CI) {
    console.log("WebGPU smoke SKIPPED:", gpu.skipped);
  } else {
    assert.equal(gpu.backend, true, gpu.skipped ?? "Expected actual WebGPU backend");
    console.log("WebGPU TSL smoke:", gpu);
  }
} finally {
  if(browser) await browser.close();
  await new Promise(resolve=>server.close(resolve));
}
