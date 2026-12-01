# R3F React and frame-loop boundaries

Avoid React state updates for every frame. Use refs or frame callbacks for transient transforms, and React state for declarative changes. Keep subscriptions and expensive work scoped; select narrow store slices. Use delta time and explicit frame priorities when order matters. Avoid allocating complex objects in hot JSX/render paths when profiling shows churn.
