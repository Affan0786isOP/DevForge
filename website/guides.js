import { css } from './pages.js'
import { scene } from './scenes.js'

// One guide per family, written by hand from that family's skill files. Search
// engines and answer engines need a page that answers a question, so add a
// guide only when there is something specific to say. Standalone skills share no
// subject and stay on the home page.
export const guides = {
  UIForge: {
    slug: 'ui-design',
    link: 'Guide to the UI design skills',
    title: 'UI design skills for Claude Code and Codex | DevForge',
    meta: 'Open-source skills that help a coding agent design and stress-test interfaces, choose colours, build dark mode, fix phone bugs and polish a whole site.',
    h1: 'UI design skills for coding agents',
    lead: 'UIForge is the DevForge family for interface work. It sends a request to one specialist, such as landing pages, colour, dark mode, phone browsers or finishing a site, so the agent reads the guidance for that job and leaves the rest alone.',
    asks: [
      ['Redesign this settings page without losing any features.', 'visual-redesign', 'diagnoses the page first, then changes it in steps while keeping behaviour, content and brand.'],
      ['Try to break this card with awful data.', 'break-ui', 'feeds it long names, missing fields, huge counts and non-Latin text, then shows what fails.'],
      ['Our dark theme flashes white when it loads.', 'dark-mode-engineering', 'covers theme flash, contrast and the surface colours of a dark theme.'],
      ['Hover states get stuck after I tap on my phone.', 'mobile-native', 'fixes touch, viewport and safe-area problems that desktop previews don’t show.'],
      ['Run a website polish pass before we launch.', 'website-polish', 'checks error pages, loading, scrolling, sharing and print across the site, then picks only the changes worth making.'],
      ['Check this page against Vercel’s interface guidelines.', 'web-design-guidelines', 'reads the source files and reports problems. It changes nothing unless you ask for fixes.'],
    ],
    limits: [
      'Animation work goes to AnimForge.',
      'Prototype and pixel-perfect only run when you ask for them.',
      'Emulators miss some phone bugs, so mobile fixes still need a real device.',
    ],
    questions: [
      ['Which skill should I use for a landing page?', 'Use landing-page-design. It covers page structure, the hero, visual rhythm and conversion. If the page already exists and must keep its content and brand, use visual-redesign.'],
      ['What is the difference between website-polish and ui-craft?', 'Use website-polish for a finishing pass over a whole site, such as its 404 page, scrolling and print styles. Use ui-craft to polish the design of one interface or component.'],
      ['Can a skill stop an interface looking AI-generated?', 'The ui-craft skill has a mode for that. It looks for generic patterns and replaces them with choices that suit the product.'],
    ],
    near: ['AnimForge', '3JSForge', 'QualityForge'],
  },
  AnimForge: {
    slug: 'web-animation',
    link: 'Guide to the animation skills',
    title: 'Web animation skills for AI coding agents | DevForge',
    meta: 'Skills that teach a coding agent to build, review, speed up or remove animation, including scroll effects, springs, gestures and reduced motion.',
    h1: 'Animation skills for coding agents',
    lead: 'AnimForge is the DevForge family for motion on the web and in React Native. It has separate skills for building animation, finding out why it stutters, reviewing it and taking it out.',
    asks: [
      ['Make this drawer feel right when I drag it.', 'animation-engineering', 'covers gestures, springs, transitions and micro-interactions for the stack you use.'],
      ['This list drops frames when it animates.', 'animation-performance', 'traces the cost through layout, paint and compositing, then suggests a cheaper approach.'],
      ['What is that bouncy popover effect called?', 'animation-vocabulary', 'turns a loose description into the proper term.'],
      ['Reveal each section as I scroll.', 'scroll-animations', 'covers reveals, scroll progress, sticky stories and parallax, with accessibility checks.'],
      ['This app has too much motion.', 'remove-animations', 'deletes or reduces animation that doesn’t help, then cleans up. It never adds any.'],
    ],
    limits: [
      'animation-performance is for web browsers. React Native stutter goes to animation-engineering.',
      'The review-animations skill only runs when you call it by name.',
      'Award-style choreography is optional and never the default.',
    ],
    questions: [
      ['Do the skills handle reduced motion?', 'Yes. The family shares one motion policy that covers timing, accessibility and performance, and reduced motion is part of its checks.'],
      ['How do I find places that need animation?', 'Use find-animation-opportunities. It reads the interface, proposes motion with exact values and rejects places that shouldn’t move. It doesn’t edit code.'],
    ],
    near: ['UIForge', '3JSForge', 'QualityForge'],
  },
  QualityForge: {
    slug: 'code-review',
    link: 'Guide to the code review skills',
    title: 'Code review and security skills for agents | DevForge',
    meta: 'Skills for reviewing pull requests, auditing security, finding bugs and removing dead code, unused packages and stale tests, with proof for each deletion.',
    h1: 'Code review and security skills for coding agents',
    lead: 'QualityForge is the DevForge family for checking code. It reviews changes, looks for bugs and security problems, and removes what nothing uses. Findings come first: an audit isn’t permission to edit.',
    asks: [
      ['Review this pull request.', 'code-review-workflow', 'covers asking for a review, carrying one out and judging the feedback you receive.'],
      ['Check this API for security holes.', 'security-audit', 'works from the source through trust boundaries, authorisation and likely attacks.'],
      ['Delete the code nobody uses.', 'prune-dead-code', 'treats each tool result as a candidate and asks for proof before anything goes.'],
      ['Which packages can we drop?', 'prune-dependencies', 'checks build, runtime and tooling use, then proves it with a clean install and build.'],
      ['Is this design more complicated than it needs to be?', 'over-engineering-review', 'compares the design with the requirements it serves. It’s read-only.'],
    ],
    limits: [
      'The three-stage bug-hunt only runs when you call it by name. Everyday debugging has its own guide.',
      'No audit can show that an application is completely secure.',
      'Uncertain or public code is kept.',
    ],
    questions: [
      ['Will the agent change my code during a review?', 'Not by default. Review and audit skills report findings, and changes need your permission.'],
      ['What is the difference between bug-hunt and code-review-workflow?', 'code-review-workflow judges a specific change, such as a pull request. bug-hunt searches for defects and has a separate step that challenges each finding before reporting it.'],
    ],
    near: ['AutoForge', 'UIForge', 'AgentForge'],
  },
  RankForge: {
    slug: 'seo',
    link: 'Guide to the SEO skills',
    title: 'SEO skills for Claude Code, Codex and Gemini CLI | DevForge',
    meta: 'Skills for technical SEO, schema, sitemaps, content briefs and AI search. RankForge starts with evidence and promises no rankings.',
    h1: 'SEO and AI search skills for coding agents',
    lead: 'RankForge is the DevForge family for search visibility. It can answer a small question, such as whether a page’s schema is valid, or run a whole programme: measure first, agree a plan, make the changes and compare the results.',
    asks: [
      ['Audit the SEO of my whole site.', 'seo-audit', 'produces a scored, prioritised report for the site.'],
      ['Can Google crawl and index this page?', 'seo-technical', 'checks crawling, indexing, rendering, mobile, security and Core Web Vitals.'],
      ['How do I get cited by ChatGPT and AI Overviews?', 'seo-geo', 'checks crawler access, clear answers and named sources, and separates evidence from myth.'],
      ['Write the structured data for this page.', 'seo-schema', 'creates or checks JSON-LD using facts that are on the page.'],
      ['Why does this page rank for the wrong searches?', 'seo-sxo', 'compares what searchers want with the kind of page you have.'],
    ],
    limits: [
      'It doesn’t guarantee rankings, traffic or AI citations.',
      'Live Google and DataForSEO data need your own accounts. Without them, the skill says what it couldn’t measure.',
      'Live pages, redirects and analytics change only with your approval.',
    ],
    questions: [
      ['What is the difference between SEO and GEO?', 'SEO helps pages appear in search results. GEO, or generative engine optimisation, is about being used and cited in AI answers. Google says optimising for its AI features is still SEO, so RankForge treats the two as one foundation.'],
      ['Does an llms.txt file improve rankings?', 'Google says it doesn’t use llms.txt for Search. RankForge reports whether you have one but gives it no weight.'],
    ],
    sources: [['Google’s guide to AI features and Search', 'https://developers.google.com/search/docs/fundamentals/ai-optimization-guide']],
    near: ['VoiceForge', 'UIForge', 'QualityForge'],
  },
  '3JSForge': {
    slug: 'threejs',
    link: 'Guide to the Three.js skills',
    title: 'Three.js skills for AI coding agents | DevForge',
    meta: 'Native Three.js skills for scenes, shaders, lighting, glTF assets, interaction and performance, covering both WebGL and WebGPU.',
    h1: 'Three.js skills for coding agents',
    lead: '3JSForge is the DevForge family for native Three.js. Each skill covers one part of a scene, from geometry and materials to shaders, loading and frame time, for both WebGL and WebGPU with TSL.',
    asks: [
      ['Set up a scene that resizes properly.', '3jsforge-fundamentals', 'covers scenes, cameras, renderers, resizing and the render loop.'],
      ['My GLB model won’t load.', '3jsforge-loaders', 'covers glTF loading, compression decoders, errors and cleanup.'],
      ['Write a water shader.', '3jsforge-shaders', 'covers GLSL, TSL node materials and vertex displacement.'],
      ['The scene runs at 20 fps on my laptop.', '3jsforge-performance', 'profiles draw calls, memory, frame time and shader stalls.'],
      ['Let people click objects in the scene.', '3jsforge-interaction', 'covers raycasting, camera controls, dragging, labels and WebXR.'],
    ],
    limits: [
      'It covers the three package and its official add-ons. React Three Fiber and Drei are out of scope.',
      'Blender, Unity, Unreal and Godot are out of scope too.',
      'It won’t switch renderer or upgrade packages without your permission.',
    ],
    questions: [
      ['Can I use these skills in a React app?', 'Yes, if the scene itself is native Three.js. React can mount the canvas. The skills don’t cover React Three Fiber’s components.'],
      ['Do they cover WebGPU?', 'Yes. WebGL and WebGPU are treated as two ways to render the same scene, and the shader and post-processing skills include TSL.'],
    ],
    near: ['AnimForge', 'UIForge', 'RobloxForge'],
  },
  RobloxForge: {
    slug: 'roblox',
    link: 'Guide to the Roblox skills',
    title: 'Roblox and Luau skills for coding agents | DevForge',
    meta: 'Skills for Roblox game design, Studio scripting, maps, interfaces, cutscenes, discovery, retention and fair monetisation.',
    h1: 'Roblox game development skills for coding agents',
    lead: 'RobloxForge is the DevForge family for making Roblox games. It covers the whole job: the core loop, the world, Luau code in Studio, the interface, and whether players find the game and come back.',
    asks: [
      ['Help me design an original Roblox game.', 'robloxforge-game-design', 'shapes the core loop and the first session before the world gets bigger.'],
      ['Player data sometimes doesn’t save.', 'robloxforge-studio', 'covers saving, replication, multiplayer state, playtests and performance.'],
      ['My map looks generic.', 'robloxforge-world', 'works on layout, lighting and a visual identity of its own.'],
      ['Players leave after one round.', 'robloxforge-retention', 'sets up analytics, finds where people drop off and tests fixes.'],
      ['Review my shop and game passes.', 'robloxforge-monetization', 'checks offers, purchase handling and the balance of the economy.'],
    ],
    limits: [
      'It doesn’t promise reach or earnings.',
      'Publishing and spending always need your permission.',
      'It separates measured results from estimates.',
    ],
    questions: [
      ['Where should I start with a new Roblox game?', 'Start with robloxforge-game-design. It suggests testing one complete encounter with a player who hasn’t paid before you expand the world or the economy.'],
      ['Can it help with Roblox thumbnails and icons?', 'Yes. robloxforge-discovery covers positioning, icon and thumbnail tests, and finding out why people don’t click.'],
    ],
    near: ['3JSForge', 'AnimForge', 'UIForge'],
  },
  REAForge: {
    slug: 'reverse-engineering',
    link: 'Guide to the reverse engineering skills',
    title: 'Reverse engineering skills for AI agents | DevForge',
    meta: 'Skills for examining authorised apps, binaries, firmware and reference motion, using REA and Reanimate for evidence-led investigation.',
    h1: 'Reverse engineering skills for coding agents',
    lead: 'REAForge combines Reverse Engineer Anything (REA) for shipped software and REA maintenance with Reanimate for authorised reference-motion evidence. Use the specialist that fits the investigation.',
    asks: [
      ['Explain how this app reads its own file format.', 'reverse-engineer-anything', 'examines binaries, packaged apps, firmware and browser targets, and backs findings with evidence.'],
      ['Measure the motion in my reference recording.', 'reanimate', 'characterises motion and compares animation evidence without implementing or copying a protected design.'],
      ['Check what this REA tool returns after a partial result.', 'rea-tool-design', 'audits REA’s tools, contracts and evidence rules.'],
      ['Fix this REA cancellation bug.', 'rea-bug-fix', 'repairs a reproduced defect where it starts.'],
    ],
    limits: [
      'Use it only on software, devices and data you own or are authorised to examine.',
      'It isn’t for bypassing DRM or licence checks.',
      'The skills don’t automatically install REA, Reanimate or tools such as Ghidra and IDA. Use available native capabilities or explicitly authorised setup.',
      'Reference motion is for authorised investigation; use original designs unless you own or have a licence to reproduce the reference.',
    ],
    questions: [
      ['Do I need it if I have the source code?', 'Usually not. Use project-intelligence to understand a source repository. REAForge is for shipped software, or for behaviour the source doesn’t explain.'],
      ['Will Reanimate build my animation?', 'No. It measures motion and compares evidence. AnimForge or 3JSForge owns original animation implementation.'],
      ['Is REA a sandbox?', 'No. It runs with your own permissions, so treat target files as untrusted.'],
    ],
    near: ['QualityForge', 'AutoForge', 'AgentForge'],
  },
  AutoForge: {
    slug: 'autoforge',
    link: 'Guide to AutoForge',
    title: 'AutoForge: how your agent picks a skill | DevForge',
    meta: 'AutoForge reads a request, picks the smallest skill that fits and keeps approval and checking in place. See its routes and its development skills.',
    h1: 'AutoForge picks the right skill for the job',
    lead: 'AutoForge is the starting point for DevForge. It reads your request, picks the smallest skill that fits and hands over. For software work it also keeps planning, approval, testing and final checks in order.',
    asks: [
      ['Add CSV export to this app.', 'autoforge', 'runs the development workflow: agree the change, build it and check it.'],
      ['Fix this bug and make sure it stays fixed.', 'test-driven-development', 'writes a failing test first, then the fix.'],
      ['Work on this without touching my current branch.', 'using-git-worktrees', 'isolates the work, using your agent’s own worktree feature when there is one.'],
      ['The feature is ready. What now?', 'finishing-a-development-branch', 'prepares it for review or merging, and leaves the decision to you.'],
      ['Show me some layouts before you build one.', 'visual-companion', 'compares options as mockups in a browser.'],
    ],
    limits: [
      'Picking a skill grants no permission to publish, install or delete.',
      'Automatic matching is a suggestion. You can always name a skill yourself.',
      'What’s available depends on your agent and its tools.',
    ],
    questions: [
      ['Do I have to use AutoForge?', 'No. You can ask for any skill by name. AutoForge is there for when you don’t know which one you need.'],
      ['How accurate is its first choice?', 'The home page shows the current score on AI-generated blind test cases, beside the target. Human validation remains open.'],
    ],
    near: ['QualityForge', 'AgentForge', 'UIForge'],
  },
  VoiceForge: {
    slug: 'writing',
    link: 'Guide to the writing skills',
    title: 'Writing and editing skills for AI agents | DevForge',
    meta: 'Skills that draft, rewrite and check prose while keeping your facts, quotes and voice. Built for clarity, not for beating AI detectors.',
    h1: 'Writing and editing skills for coding agents',
    lead: 'VoiceForge is the DevForge family for prose that people will read. It drafts new text, rewrites stiff text and checks that the facts survived the edit.',
    asks: [
      ['Make this announcement sound less robotic.', 'blader-rewrite', 'rewrites the text once and keeps its facts, names, numbers and quotes.'],
      ['Did my edit change the meaning?', 'shir-validation', 'compares the two versions and reports problems. It doesn’t rewrite.'],
      ['Find odd characters and repeated patterns.', 'sloptrim-diagnostics', 'runs a local check and leaves the text alone.'],
      ['Write the release notes for this version.', 'voiceforge', 'drafts from your brief in your voice.'],
    ],
    limits: [
      'It won’t tune text to get past AI or academic integrity detectors.',
      'A pattern match is never treated as proof that AI wrote something.',
      'If a draft already reads well, it’s left alone.',
    ],
    questions: [
      ['Can it humanise AI-written text?', 'Yes, by making the writing clearer and closer to your voice. It isn’t built to hide who or what wrote it.'],
      ['Will a rewrite change my facts?', 'It’s told not to. Claims and quotes are recorded before the rewrite and compared afterwards, but you should still read the result.'],
    ],
    near: ['RankForge', 'UIForge', 'AutoForge'],
  },
  AgentForge: {
    slug: 'subagents',
    link: 'Guide to the subagent skills',
    title: 'Subagent skills for Claude Code and others | DevForge',
    meta: 'Skills for splitting work between subagents: when tasks can run in parallel, what each worker is told, and how the results are checked.',
    h1: 'Subagent skills for coding agents',
    lead: 'AgentForge is the DevForge family for sharing work between subagents. It splits the job, gives each worker clear instructions and separate files, and checks what comes back.',
    asks: [
      ['Look into these three failures at the same time.', 'dispatching-parallel-agents', 'runs independent tasks together when your agent supports it.'],
      ['Carry out this approved plan with subagents.', 'subagent-driven-development', 'gives each task a fresh worker, then a separate reviewer.'],
      ['Split this migration between agents.', 'agentforge', 'sets the order, who owns which files and what counts as done.'],
    ],
    limits: [
      'It starts only after AutoForge decides that subagents are worth using. One agent is often enough.',
      'Workers never approve their own work.',
      'Delegating gives a subagent no extra permissions.',
    ],
    questions: [
      ['When should a task use subagents?', 'When parts of it are independent and can be checked separately. A small, contained fix is usually better with one agent.'],
      ['How do parallel agents avoid overwriting each other?', 'Each agent that writes files gets its own worktree and branch. Anything they share has one owner, or is passed from one to the next.'],
    ],
    near: ['AutoForge', 'QualityForge', 'REAForge'],
  },
}

const style = (base) => `${css(base)}
body{display:block;font-size:19px;line-height:1.5}
header{display:flex;justify-content:space-between;align-items:center;gap:20px}
header nav{display:flex;gap:4px 24px}
nav a,.near a{min-height:44px;display:inline-flex;align-items:center;color:inherit;text-underline-offset:.25em;text-decoration:underline 1px #7f95ab}
main{display:block}
h1,h2{font-family:Display,Arial Narrow,sans-serif;font-weight:850;letter-spacing:-.02em;text-wrap:balance}
h1{font-size:clamp(48px,7vw,92px);line-height:.92;letter-spacing:-.03em;margin:0 0 24px}
h2{font-size:clamp(34px,4.4vw,52px);line-height:1;margin:0 0 22px}
h3{font-size:20px;line-height:1.25;margin:0;font-weight:750}
section{padding:44px 0;border-top:1px solid #21456b}
.top{display:grid;grid-template-columns:1.25fr 1fr;gap:56px;align-items:center;padding:56px 0 64px;border:0}
.top p{max-width:36em;margin:0}
.crumbs{font-size:15px;color:#b4c3d3;margin:0 0 14px}
.crumbs a{color:inherit;display:inline-block;padding:10px 0}
.scene{width:100%;overflow:visible;stroke:#9db1c6;fill:none;stroke-width:2.6;stroke-linejoin:round;stroke-linecap:round}
.scene .hot{stroke:#ff6b0b;stroke-width:4}
.scene text{fill:#9db1c6;stroke:none;font:600 26px ui-monospace,Menlo,Consolas,monospace;text-anchor:middle}
.scene text.hot{stroke:none;fill:#ff8919}
.scene .dot{fill:#ff6b0b;stroke:none}
.asks,.all,.limits{list-style:none;margin:0;padding:0}
.asks li{display:grid;grid-template-columns:1fr 1fr;gap:6px 48px;padding:18px 0;border-top:1px solid #21456b}
.asks li:first-child{border:0;padding-top:0}
.asks q{font-weight:700;font-size:21px;line-height:1.3;quotes:"“" "”"}
.asks p,.qa p,.all p{margin:0;color:#dbe3eb}
.asks a,.qa a,.limits a,.start a{color:#ff9a42;text-underline-offset:.2em}
.all{columns:2;column-gap:48px}
.all li{break-inside:avoid;padding:0 0 24px;scroll-margin-top:24px}
.all a{color:inherit;display:inline-block;padding:4px 0;text-underline-offset:.25em;text-decoration:underline 1px #7f95ab}
.all p{font-size:17px}
:target h3 a{color:#ff9a42}
.two{display:grid;grid-template-columns:1fr 1fr;gap:48px}
.limits li{padding:0 0 12px 22px;position:relative}
.limits li::before{content:'';position:absolute;left:0;top:.62em;width:10px;height:3px;background:#ff6b0b}
.qa h3{margin-top:22px}.qa h3:first-of-type{margin-top:0}.qa p{margin-top:6px}
pre{margin:14px 0;padding:14px 16px;white-space:pre-wrap;background:#0a2949;border-radius:6px;font:16px/1.5 ui-monospace,Menlo,Consolas,monospace}
.near{display:flex;flex-wrap:wrap;gap:0 28px}
footer{border-top:1px solid #21456b;padding:20px 0;font-size:15px;color:#b4c3d3}
footer a{color:inherit;display:inline-block;padding:8px 0}
pre:focus-visible{outline:3px solid #ff8919;outline-offset:3px}
@media (hover:hover) and (pointer:fine){nav a:hover,.near a:hover,.all a:hover,.crumbs a:hover,footer a:hover{text-decoration:underline 2px #ff6b0b}.asks a:hover,.qa a:hover,.start a:hover{text-decoration-thickness:2px}}
@media (width<768px){body{font-size:17px}.top,.two,.asks li{grid-template-columns:1fr}.top{padding:24px 0 40px;gap:28px}.top .scene{width:min(100%,300px)}.all{columns:1}.two{gap:40px}}
`

export function guide(name, { base, canonical, repo, file, skills, author, robots, share, total }) {
  const it = guides[name]
  const url = canonical + 'skills/' + it.slug
  const escape = (text) => text.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('"', '&quot;')
  const mark = (skill) => `<a translate="no" href="#${skill}">${skills.find((s) => s.id === skill).name}</a>`
  const data = {
    '@context': 'https://schema.org',
    '@graph': [
      {
        '@type': 'CollectionPage', '@id': url + '#page', url, name: it.h1, description: it.meta, inLanguage: 'en', author,
        isPartOf: { '@type': 'WebSite', '@id': canonical + '#website', name: 'DevForge', url: canonical },
        breadcrumb: { '@id': url + '#crumbs' },
        mainEntity: {
          '@type': 'ItemList', name: name + ' skills', numberOfItems: skills.length,
          itemListElement: skills.map((s, i) => ({ '@type': 'ListItem', position: i + 1, name: s.name, url: url + '#' + s.id })),
        },
      },
      {
        '@type': 'BreadcrumbList', '@id': url + '#crumbs',
        itemListElement: [
          { '@type': 'ListItem', position: 1, name: 'DevForge', item: canonical },
          { '@type': 'ListItem', position: 2, name: it.h1, item: url },
        ],
      },
    ],
  }
  return `<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>${it.title}</title>
<meta name="description" content="${escape(it.meta)}">
<link rel="canonical" href="${url}">
${robots}
<meta name="theme-color" content="#020F21">
<meta property="og:site_name" content="DevForge"><meta property="og:type" content="website">
<meta property="og:title" content="${it.h1}"><meta property="og:description" content="${escape(it.meta)}">
<meta property="og:url" content="${url}"><meta property="og:image" content="${escape(share)}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="DevForge: ${total} skills for coding agents"><meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">${JSON.stringify(data).replaceAll('<', '\\u003c')}</script>
<link rel="icon" type="image/png" sizes="96x96" href="${base}favicon.png">
<link rel="preload" href="${base}fonts/sofia-sans-extra-condensed.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="${base}fonts/sofia-sans.woff2" as="font" type="font/woff2" crossorigin>
<style>${style(base)}</style></head>
<body><header><a class="brand" translate="no" href="${base}"><img src="${base}favicon.svg" width="40" height="40" alt="">DevForge</a>
<nav aria-label="Main"><a href="${base}#skills">All skills</a><a href="${repo}">GitHub</a></nav></header>
<main><section class="top"><div><nav class="crumbs" aria-label="Breadcrumb"><a href="${base}">DevForge</a> / <span translate="no" aria-current="page">${name}</span></nav>
<h1>${it.h1}</h1><p>${it.lead}</p></div>${scene(name)}</section>
<section><h2>What you can ask for</h2><ul class="asks">${it.asks
    .map(([ask, skill, does]) => `<li><q>${ask}</q><p>${mark(skill)} ${does}</p></li>`)
    .join('')}</ul></section>
<section class="two"><div><h2>Limits</h2><ul class="limits">${it.limits.map((l) => `<li>${l}</li>`).join('')}</ul></div>
<div class="qa"><h2>Questions</h2>${it.questions.map(([q, a]) => `<h3>${q}</h3><p>${a}</p>`).join('')}${(it.sources ?? []).map(([text, href]) => `<p>Source: <a href="${href}">${text}</a></p>`).join('')}</div></section>
<section><h2>All ${skills.length} <span translate="no">${name}</span> skills</h2><ul class="all">${skills
    .map((s) => `<li id="${s.id}"><h3><a translate="no" href="${file(s)}">${s.name}</a></h3><p>${escape(s.description.replaceAll('`', ''))}</p></li>`)
    .join('')}</ul></section>
<section class="start"><h2>Use them</h2><p>Give your agent this line. It works in Claude Code, Codex, Gemini CLI or any agent that can read GitHub.</p>
<pre translate="no" tabindex="0">Read github.com/Affan0786isOP/DevForge and use its ${skills[0].name} skill.</pre>
<p>You can also <a href="${base}#setup">connect the MCP server or install the skills in a project</a>.</p></section>
<section><h2>Related guides</h2><div class="near">${it.near.map((n) => `<a href="${base}skills/${guides[n].slug}">${guides[n].h1}</a>`).join('')}</div></section></main>
<footer>DevForge is a project by <a href="https://github.com/Affan0786isOP" translate="no">Affan0786isOP</a>. Some skills are adapted from other projects. See <a href="${repo}/blob/main/docs/third-party-notices.md">sources and licences</a>.</footer>
</body></html>`
}
