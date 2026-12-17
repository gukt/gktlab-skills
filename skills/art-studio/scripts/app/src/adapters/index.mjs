import * as meowdoku from './meowdoku.mjs'

// Only load trusted studio modules. Project JSON selects a registered adapter by name.
const cocos = {
  directories: ['assets', 'native/engine'],
  assetRoot: 'assets',
  readId: (bytes) => JSON.parse(bytes).uuid,
  guide: { 待分类: '确认用途后补充家族规范。' },
  baseRule: '记录需要保留的视觉特征与允许调整的部分。',
  describe: (_file, _old, name) => ({ name, family: '待分类', scenes: [], source: '磁盘扫描' }),
  checks: {},
  refs: [],
}
const adapters = new Map([
  ['cocos', cocos],
  [
    'unity',
    {
      ...cocos,
      assetRoot: 'game/Assets',
      directories: ['game/Assets'],
      readId: (bytes) => /^guid:\s*([a-f0-9]{32})\s*$/im.exec(bytes.toString('utf8'))?.[1],
    },
  ],
  ['meowdoku', { ...cocos, ...meowdoku }],
])

export function adapterFor(name) {
  if (!adapters.has(name)) throw Error('未知适配器')
  return adapters.get(name)
}
