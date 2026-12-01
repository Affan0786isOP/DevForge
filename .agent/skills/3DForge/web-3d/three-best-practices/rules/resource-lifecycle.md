# Three.js resource lifecycle

Treat GPU resources as owned objects with explicit lifetimes. Reuse geometries/materials/textures where safe; dispose owned resources when their last consumer is gone. Do not dispose shared resources from a component that does not own them. Track render targets, dynamically generated textures, and renderer/context lifecycle. Test route changes and repeated mount/unmount for leaks.
