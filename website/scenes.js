// One line drawing per family. Strokes with the class "hot" are ember.
// pathLength lets the stylesheet draw every stroke as its chapter scrolls in.
const p = (d, hot) => `<path pathLength="1"${hot ? ' class="hot"' : ''} d="${d}"/>`
const box = (x, y, w, h, hot) => p(`M${x} ${y}h${w}v${h}h${-w}Z`, hot)
const dot = (x, y, r = 6) => `<circle class="dot" cx="${x}" cy="${y}" r="${r}"/>`
const ring = (x, y, r, hot) =>
  p(`M${x - r} ${y}a${r} ${r} 0 1 0 ${2 * r} 0a${r} ${r} 0 1 0 ${-2 * r} 0`, hot)
const cube = (x, y, s, hot) => {
  const w = s * 0.87
  const h = s / 2
  return p(
    `M${x} ${y}l${w} ${h}v${s}l${-w} ${h}l${-w} ${-h}v${-s}ZM${x - w} ${y + h}l${w} ${h}l${w} ${-h}M${x} ${y + s}v${s}`,
    hot,
  )
}
const drawings = {
  // An interface on the drafting table.
  UIForge:
    box(30, 30, 300, 210) + p('M30 62H330M110 62V240') + p('M46 88H94M46 108H84M46 128H94') +
    box(130, 82, 180, 62) + box(130, 160, 82, 60) + box(228, 160, 82, 60, true) +
    p('M286 200l0 44l12 -11l9 18l9 -5l-9 -17l16 -2Z', true),
  // An ease-out curve, sampled at equal times.
  AnimForge:
    p('M40 30V240H330') + p('M40 240C80 60 160 50 330 50', true) +
    [[40, 240], [62, 164], [95, 109], [143, 74], [215, 56], [330, 50]]
      .map(([x, y], i) => ring(x, y, 9, i === 5)).join('') + p('M330 50V240'),
  // A diff under the glass.
  QualityForge:
    box(40, 26, 200, 220) + p('M62 58H150M62 84H200M62 110H130M62 188H190M62 214H140') +
    p('M62 136H180M62 162H150', true) + ring(232, 160, 58) + p('M274 202L326 252') +
    p('M208 160l18 18l34 -38', true),
  // A result climbing to the top of the page.
  RankForge:
    box(40, 28, 210, 46, true) + box(40, 92, 210, 40) + box(40, 150, 210, 40) + box(40, 208, 210, 40) +
    p('M56 112H170M56 170H200M56 228H150') + p('M56 51H200', true) +
    p('M300 246V40M276 66L300 40L324 66', true),
  // A wireframe solid.
  '3JSForge':
    p('M180 20L300 88V192L180 260L60 192V88Z') + p('M180 20L240 122L300 192M180 20L120 122L60 192M60 88L120 122H240L300 88') +
    p('M120 122L180 226L240 122M180 226V260M60 192L180 226L300 192') + p('M120 122H240L180 226Z', true) +
    dot(180, 226) + dot(120, 122) + dot(240, 122),
  // Blocks, and a flag at the finish.
  RobloxForge:
    cube(120, 136, 54) + cube(214, 136, 54) + cube(167, 163, 54) + cube(214, 82, 54) +
    p('M214 108V24L262 42L214 60', true),
  // The first bytes of an ELF file.
  REAForge:
    ['7F 45 4C 46', '02 01 01 00', '00 00 00 00', '03 00 3E 00']
      .map((row, y) => row.split(' ')
        .map((byte, x) => `<text${y ? '' : ' class="hot"'} x="${66 + x * 66}" y="${72 + y * 52}">${byte}</text>`).join('')).join('') +
    p('M50 36H34V96H50M296 36H312V96H296', true) + p('M34 250H312'),
  // One request, one route.
  AutoForge:
    ring(50, 136, 18, true) + ring(166, 136, 26) + p('M68 136H140M192 136H288', true) +
    p('M184 117L288 44M184 155L288 228') + box(288, 24, 44, 40) + box(288, 116, 44, 40, true) + box(288, 208, 44, 40),
  // A line struck out and written again.
  VoiceForge:
    p('M40 50H320M40 84H270M40 220H300M40 252H210') + p('M40 136H290') +
    p('M34 146C80 122 110 152 150 134S240 122 298 138', true) + p('M40 180H226', true) + p('M240 164V196', true),
  // Work handed out and brought back.
  AgentForge:
    ring(180, 136, 34) + ring(64, 58, 22) + ring(296, 58, 22) + ring(64, 214, 22) + ring(296, 214, 22, true) +
    p('M82 70L152 117M278 70L208 117M82 202L152 155') + p('M208 155L278 202', true) + p('M166 136l10 10l20 -22', true),
  // A bench of separate tools.
  Standalone:
    box(40, 34, 74, 74) + ring(180, 71, 38) + p('M284 32L326 108H242Z') +
    p('M77 158L114 180V222L77 244L40 222V180Z', true) + p('M142 164H218M142 201H218M142 238H218') +
    p('M246 160L322 242M322 160L246 242'),
}
export const scene = (name) =>
  `<svg class="scene" viewBox="20 10 330 265" aria-hidden="true">${drawings[name] ?? ''}</svg>`
export const drawn = Object.keys(drawings)
