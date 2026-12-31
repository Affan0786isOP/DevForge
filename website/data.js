import { readFileSync } from 'node:fs'
import { parse } from 'yaml'

const read = (path) =>
  readFileSync(new URL('../' + path, import.meta.url), 'utf8')
export const families = {
  RankForge: 'Search visibility',
  UIForge: 'Interface design',
  '3JSForge': '3D',
  AnimForge: 'Motion',
  QualityForge: 'Code review',
  RobloxForge: 'Roblox games',
  REAForge: 'Reverse engineering',
  AutoForge: 'Lifecycle',
  VoiceForge: 'Writing',
  AgentForge: 'Agent coordination',
  Standalone: 'Individual skills',
}
export const taglines = {
  RankForge: 'Audit a site, plan the work and measure its search visibility.',
  UIForge: 'Design an interface, try to break it and finish the whole site.',
  '3JSForge': 'Build native Three.js scenes, from geometry to shaders.',
  AnimForge: 'Add motion where it helps and remove it where it doesn’t.',
  QualityForge: 'Hunt bugs, review changes and prune what nothing uses.',
  RobloxForge: 'Design, build and grow Roblox experiences.',
  REAForge: 'Inspect authorised shipped software and measure reference motion.',
  AutoForge: 'Start here. It finds the right skill and sees software work through.',
  VoiceForge: 'Draft, rewrite and check your writing.',
  AgentForge: 'Split work between subagents and verify what comes back.',
  Standalone: 'Focused skills that work without a family.',
}
export function description(source) {
  const front = source.match(/^---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)/)
  const value = front && parse(front[1]).description
  if (typeof value !== 'string' || !value.trim())
    throw Error('Missing description')
  return value.trim()
}
export function load(policy = JSON.parse(read('routing/policy.json'))) {
  const entries = Object.entries(policy).filter(
    ([, s]) => !['reference', 'embedded'].includes(s.mode),
  )
  const owners = Object.groupBy(entries, ([, s]) => s.owner)
  const skills = entries.map(([id, { owner, path, mode }]) => {
    const family = path.split('/')[0]
    const group = owners[owner].length === 1 ? 'Standalone' : family
    if (!Object.hasOwn(families, group))
      throw Error('Missing family label for ' + group)
    const lead = group !== 'Standalone' && owner === id
    const name =
      (lead || group === 'Standalone') && family.toLowerCase() === id
        ? family
        : id
    return {
      id,
      name,
      group,
      lead,
      path,
      mode,
      description: description(read('.agent/skills/' + path)),
    }
  })
  const percent = JSON.parse(read('evaluation/first-pass.json')).ai_holdout.top1
    .percent
  if (!Number.isFinite(percent)) throw Error('Missing evaluation')
  return { skills, percent }
}
