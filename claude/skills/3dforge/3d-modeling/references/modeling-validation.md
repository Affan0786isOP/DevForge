# Modeling validation checklist

Use this as a review aid, not an automatic pass/fail gate.

- Confirm scale, units, silhouette, intended camera distance, and target asset role.
- Inspect shading artifacts, normals, smoothing, and hard-edge strategy.
- Check non-manifold geometry, duplicate vertices/faces, internal faces, and transform state where relevant.
- Review UV seams, overlap policy, texel density, and texture resolution for the intended bake/render pipeline.
- Test deformation or subdivision if the asset will use it.
- Export a sample and inspect it in the destination engine/DCC; validate material slots, scale, orientation, and naming.
- Allow deliberate exceptions when supported by downstream requirements.
