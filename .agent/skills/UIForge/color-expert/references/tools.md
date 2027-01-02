# Reproducible local workflow

From the specialist directory use Python 3.10+ and write outputs to any scratch directory (`scratch/` below). Quote hex strings in shell commands. Pillow is optional and used only for image extraction.

```sh
python -B scripts/generate-palette.py "#265bc2" --direction familiar > scratch/familiar.json
python -B scripts/generate-palette.py "#265bc2" --direction distinctive > scratch/distinctive.json
python -B scripts/generate-palette.py "#265bc2" --direction experimental > scratch/experimental.json
python -B scripts/validate-palette.py scratch/distinctive.json
python -B scripts/preview-palette.py scratch/familiar.json scratch/distinctive.json scratch/experimental.json > scratch/options.svg
python -B scripts/validate-contrast.py scratch/distinctive.json
python -B scripts/validate-contrast.py "#111111" "#ffffff" --kind body --aaa
python -B scripts/simulate-cvd.py "#265bc2" "#ca3245"
python -B scripts/extract-palette.py logo.png --count 6
python -B scripts/export-tokens.py scratch/distinctive.json --format css > scratch/theme.css
python -B scripts/export-tokens.py scratch/distinctive.json --format tailwind > scratch/theme-v4.css
python -B scripts/export-tokens.py scratch/distinctive.json --format json > scratch/theme.json
python -B -m unittest discover -s tests
```

Windows PowerShell 5.1 writes UTF-16 with `>`. The bundled tools read it, but other tools may not: for a file that leaves this workflow, replace `> theme.css` with `| Out-File -Encoding utf8 theme.css`.

The JSON palette maps names to opaque #RRGGBB values. Each theme maps roles to palette keys. Keep role sets identical, preserve direction as a short display label, and revalidate after edits. Use on-primary for button text and primary for its fill. Apply the focus ring with a surface gap. CSS defaults to light with data-theme overrides. Adapt selectors to the project. Tailwind v4 uses inline theme aliases.

The contrast CLI exits nonzero on a failed pair. Single-pair kinds are body, large and ui. The theme matrix checks 148 declared combinations. Disabled pairs use a 2.5:1 design target, below `muted` so the control reads as inactive; WCAG sets no minimum for inactive controls. Chart series have their own hues and lightness steps, separate from action and status colours. Inspect other combinations separately. The palette audit rejects malformed colours and reports close or identical colours within actions, statuses and chart series (OKLab distance below 0.055, a heuristic). Warnings need design review even when contrast passes. Reusing the same neutral across unrelated roles is allowed. The generator maps to sRGB before serialization. Neither tool certifies an entire page.

Image extraction uses at most a 512-pixel thumbnail on its longest side and counts fully opaque samples after resizing. Convert profiled inputs to sRGB first. Small or translucent accents can disappear. Crop and sample exact source pixels separately for matching. No uploads.
