# Blender procedural patterns

## Generated data ownership
Use a dedicated collection, predictable names, explicit materials, and safe output paths. Do not delete unrelated scene data or overwrite source assets without authorization.

## Mesh generation
Validate vertex/face indices, dimensions, scale, normals, manifoldness, and destination requirements. Use bmesh for supported mesh operations and update mesh data deliberately. Keep parameters exposed and deterministic.

## Batch/headless runs
Pin Blender version, capture exit code/logs, validate output existence and size, and use temporary output before promotion. Test one representative asset before a large batch.
