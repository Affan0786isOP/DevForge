# Composition pass

1. Pick one known scale reference in the same depth plane, such as the actual avatar beside a doorway. Derive adjacent prop dimensions from their ratios. Walk a tall avatar and two passing players through the tightest opening.
2. Trace the playable perimeter. Finish exposed slab edges, vary elevation where it clarifies a destination and keep the playable boundary distinct from distant scenery. Bind backdrop offsets to the current route bounds. Extend the longest route and check both ends for scenery intruding onto the path.
3. Capture forward and reverse views at every decision. Inspect signs against roofs, foliage and lamp heads. Try moving the sign into negative space before deleting useful foreground depth.
4. For a style change, inspect sky, ground, distant silhouettes and street furniture together. Vary prop families in clusters with purposeful clearings. Keep collision and navigation cues stable across random seeds.

## Streaming and lighting choices

- A crossing or switch that breaks when only partly loaded: set its model's [streaming mode](https://create.roblox.com/docs/workspace/streaming) to `Atomic`. Put route cues near the player so they survive when distant scenery is missing. `Persistent` is for the rare object that must always exist on the client, not a blanket fix for broad scenery.
- A route that reads only at high quality: compare `Lighting.LightingStyle` (`Soft` or `Realistic`) at low quality, and set `PrioritizeLightingQuality` to keep shading (`true`) or view distance (`false`) as quality drops. See [lighting](https://create.roblox.com/docs/environment/lighting).

Retest the streamed crossing and its recovery route at low graphics and in a phone view.

Record camera, screen size, obstruction, proposed change and matched recapture. A grid can be intentional. Preserve it when it communicates the mechanic.

Adapted by DevForge. See [sources and licenses](../PROVENANCE.md#composition).
