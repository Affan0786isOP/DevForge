# Changelog

Notable changes to DevForge. There are no tagged releases yet, so install a commit to stay on a known version.

## Unreleased

### Fixed

- Updated `certifi`, `msgpack`, `urllib3` (DemoForge lock) and `PyYAML` for published advisories. Pillow has no fixed release for GHSA-rr9w-vmjp-9cg9; it is a CI-only dependency here and the affected `ImageMath` operators are not used.
- Installed RustForge and writing-skills packages now include the documents they tell the agent to read.
- The package check now reports missing files linked at or below a document's folder.
- `scripts/validate.py --core` needs no Node. A bash launcher that cannot start on Windows now skips the shell tests.

### Changed

- CI runs each suite once for each interpreter and platform configuration, and on pushes only for `main`.

## Releasing (repository owner)

No tag or release has been created. For the first one: rename "Unreleased" to the version and date, tag the reviewed commit, and publish a GitHub release with that section as its notes.
