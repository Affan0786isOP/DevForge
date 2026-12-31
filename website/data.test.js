import test from 'node:test'
import assert from 'node:assert/strict'
import { load, description, families, taglines } from './data.js'
import { drawn } from './scenes.js'

test('live routing inventory', () => {
  const { skills, percent } = load()
  assert.equal(skills.length, 112)
  assert.equal(skills.filter((s) => s.group === 'Standalone').length, 14)
  assert.equal(skills.filter((s) => s.lead).length, 10)
  assert.equal(
    skills.find((s) => s.id === 'security-audit').group,
    'QualityForge',
  )
  assert.equal(skills.find((s) => s.id === 'website-polish').group, 'UIForge')
  assert.equal(skills.find((s) => s.id === 'reanimate').group, 'REAForge')
  assert.ok(skills.some((s) => s.description.length > 190))
  assert.equal(percent, 56.85)
})
test('invalid source data fails', () => {
  assert.throws(() => description('---\nname: x\n---\n'), /description/)
  assert.throws(
    () => load({ x: { path: 'X/SKILL.md', owner: 'x', mode: 'owner' } }),
    /ENOENT/,
  )
  assert.throws(
    () =>
      load({
        x: { path: 'X/SKILL.md', owner: 'x', mode: 'owner' },
        y: { path: 'X/y/SKILL.md', owner: 'x', mode: 'specialist' },
      }),
    /family label/,
  )
})
test('every family has a tagline and a drawing', () => {
  assert.deepEqual(Object.keys(taglines), Object.keys(families))
  assert.deepEqual([...drawn].sort(), Object.keys(families).sort())
})
