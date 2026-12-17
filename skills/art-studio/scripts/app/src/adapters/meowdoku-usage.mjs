// Read the owning TS and JSON as data. Never run code from the attached game.
import { readFileSync, existsSync, realpathSync } from 'node:fs'
import { createHash } from 'node:crypto'
import { join, basename } from 'node:path'
const main = 'assets/scripts/generated/main.ts',
  profile = 'assets/scripts/Profile.ts',
  packs = 'assets/scripts/ContentPacks.ts'
const script = (n) => 'assets/scripts/generated/' + n + '.ts'
const spine = 'assets/scripts/SpineView.ts',
  guide = 'assets/content/gameplay/rank-guide.json',
  pattern = script('pattern-view')
const seq = script('rank-sequence')
const fileStem = (p) => basename(p).replace(/\.[^.]+$/, '')
export function matchesAsset(logical) {
  if (logical.startsWith('assets/effect/texture/ui/home-background-'))
    return logical.replace('assets/effect/texture/', 'assets/content/home/textures/')
  if (logical.startsWith('assets/effect/texture/'))
    return logical.replace('assets/effect/texture/', 'assets/content/feedback/textures/')
  const id = logical.replace(/^assets\/sprites\//, '')
  if (id.startsWith('setting/')) return 'assets/content/settings/sprites/' + id.slice(8)
  if (id.startsWith('profile/avatars/')) return 'assets/content/profile/sprites/' + id.slice(8)
  if (id.startsWith('profile/') && !id.startsWith('profile/frames/'))
    return 'assets/content/profile/sprites/' + id.slice(8)
  if (id.startsWith('daily_streak/') && !id.endsWith('/paw.png'))
    return 'assets/content/streak/sprites/' + id.slice(13)
  const bundle =
    /^(home\/|common\/(cat_face|icon_settings)\.|game\/(icon_timer|daily_record)\.|daily_streak\/paw\.)/.test(
      id,
    )
      ? 'home'
      : /^common\/btn_(close|shadow_restart)/.test(id)
        ? 'settings'
        : id.startsWith('win/')
          ? 'settlement'
          : 'gameplay'
  return 'assets/content/' + bundle + '/sprites/' + id
}
export function inventory(root, assets, audit) {
  const files = new Map(),
    warnings = audit.warnings
  function read(rel) {
    if (!files.has(rel)) {
      const file = join(root, rel)
      if (!existsSync(file) || realpathSync(file) !== file) {
        warnings.push(rel + ' 缺失或不可读取')
        files.set(rel, '')
      } else files.set(rel, readFileSync(file, 'utf8'))
    }
    return files.get(rel)
  }
  const evidence = (file, needle, note) => {
    const body = read(file),
      pos = body.indexOf(needle)
    return pos < 0 ? null : { file, line: body.slice(0, pos).split('\n').length, note }
  }
  const m = (text, note) => evidence(main, text, note)
  const config = (file) => {
    try {
      return JSON.parse(read(file))
    } catch {
      warnings.push(file + ' 解析失败')
      return {}
    }
  }
  const assetsLegacy = new Map(assets.map((a) => [a.id, a.scenes]))
  const source = read(main)
  const sprites = source.match(/const sprite\s*=\s*\{([\s\S]*?)\n\s*\};/)?.[1] || ''
  if (!sprites) warnings.push('未定位 main.ts 中的 sprite 映射')
  const byPath = new Map(assets.filter((a) => a.path).map((a) => [a.path, a]))
  const spriteKeys = new Map()
  for (const [, key, v] of sprites.matchAll(/^\s*["']?([\w-]+)["']?\s*:\s*["']([^"']+)["']/gm)) {
    spriteKeys.set(matchesAsset(v + '.png'), { key, ref: m('"' + v + '"', '资源别名 ' + key) })
  }
  const ids = (key) =>
    read(profile)
      .match(new RegExp(key + '\\s*=\\s*\\[([0-9, ]+)\\]'))?.[1]
      .split(',')
      .map(Number) || []
  const avatars = ids('PROFILE_AVATAR_IDS'),
    frames = ids('PROFILE_FRAME_IDS')
  const patterns =
    read(pattern)
      .match(/ORIGINAL_PATTERN_NAMES\s*=\s*\[([^\]]+)\]/)?.[1]
      .match(/[a-z]+/g) || []
  if (patterns.length !== 12 || new Set(patterns).size !== 12) warnings.push('图案槽位不是 12 个唯一值')
  const frameLoader = evidence(
    'assets/scripts/platform/Platform.ts',
    'path + "/spriteFrame"',
    '自动图集以 SpriteFrame 导入',
  )
  const manifest = 'assets/content/gameplay/feedback-asset-manifest.json'
  const audio = 'assets/content/home/audio-haptics.json'
  const textureData = config(guide).textures
  const textures = Array.isArray(textureData) ? textureData.filter((v) => typeof v === 'string') : []
  if (!textures.length) warnings.push('未读到说明页纹理清单')
  for (const [file, item] of spriteKeys)
    if (!byPath.has(file)) warnings.push('映射缺失 ' + item.key + ' → ' + file)
  for (const [type, list] of [
    ['avatars', [0, ...avatars]],
    ['frames', frames],
  ]) {
    for (const id of list) {
      const f = matchesAsset(
        'profile/' +
          type +
          '/' +
          (type === 'avatars' ? 'head_' : 'frame_') +
          String(id).padStart(4, '0') +
          '.png',
      )
      if (!byPath.has(f)) warnings.push('编号对应文件缺失 ' + f)
    }
  }
  for (const v of textures) if (!byPath.has(matchesAsset(v))) warnings.push('说明页贴图缺失 ' + v)
  for (const key of patterns)
    if (!byPath.has(matchesAsset('game/pattern_icon/pattern_' + key + '.png')))
      warnings.push('图案缺失 ' + key)
  const connect = (...paths) => {
    const group = paths.map((p) => byPath.get(p)).filter(Boolean)
    for (const a of group)
      a.links = [...new Set([...a.links, ...group.filter((b) => a !== b).map((b) => b.id)])]
  }
  const setting = 'assets/content/settings/sprites/'
  const rank = 'assets/content/feedback/spine/ui_box02/',
    gift = rank + 'RankBoxes.png'
  const illustration = matchesAsset('rank_activity/htp_tier3_box.png')
  const sound = 'assets/content/audio/sfx/'
  const byId = (key) => [...spriteKeys].find(([, x]) => x.key === key)?.[0]
  for (const a of assets) {
    const p = a.path
    if (!p) continue
    const stem = fileStem(p)
    const mapping = spriteKeys.get(p)
    function use(scenes, usage, refs, grade = 'code-verified', status = 'active') {
      if (!refs.length || refs.some((r) => !r)) {
        warnings.push('待复查引用 ' + p + ' · ' + usage)
        return
      }
      a.scenes = [...new Set([...(a.references.length ? a.scenes : []), ...scenes])]
      a.usage = [a.usage, usage].filter(Boolean).join(' · ')
      a.references.push(...refs)
      if (a.grade !== 'code-verified') a.grade = grade
      a.source = a.grade === 'code-verified' ? '源码核对' : '代码推导'
      a.evidence = a.usage
      a.status = status
    }
    if (a.family === '玩法道具') {
      const ref = evidence(
        script('tool-unlocks'),
        "icon:'" + mapping?.key + "'",
        '解锁条件 ' + mapping?.key,
      )
      if (ref && mapping?.ref) {
        a.grade = 'code-verified'
        a.status = 'active'
        a.references.push(mapping.ref, ref)
      } else {
        a.source = '待核对'
        a.evidence = '道具别名或解锁配置已变化'
        warnings.push(p + ' 道具映射失效')
      }
    }
    const pack = (file) => {
      const ref = evidence(file, 'cc.SpriteAtlas', '同目录自动图集，需构建核对')
      if (!ref) return null
      return {
        ...ref,
        hash: createHash('sha256')
          .update(read(file))
          .update(read(file + '.meta'))
          .digest('hex'),
      }
    }
    if (p.includes('/game/score_font/')) {
      const n = Number(stem.slice(-2))
      use(
        ['得分反馈'],
        '分数字形 ' + (n === 10 ? '+' : n) + '。检查连续数字间距、加号和缺图回退。',
        [
          pack(p.slice(0, p.lastIndexOf('/') + 1) + 'score-digits.pac'),
          frameLoader,
          evidence(manifest, stem + '.png', '反馈资源清单'),
          evidence(script('feedback-view'), 'digit === "+"', '按序号读取数字和加号'),
        ],
        'derived-from-code',
      )
    }
    if (p.endsWith('/ui_cat_icon/maomi_fuor.png'))
      use(['棋盘与工具'], '棋盘猫出现与待机切换，核对耳朵边界和连续放猫。', [
        evidence(spine, 'data("ui_cat_icon/maomi_fuor")', '骨架加载'),
        evidence(spine, '["Appear", "idle"]', '动作名'),
      ])
    if (p.includes('/ui_like_hand/')) {
      const key = { LikeHand_1: 'like', LikeHand_2: 'clap', LikeHand_3: 'trumpet', LikeHand_7: 'star' }[
        stem
      ]
      if (key)
        use(['棋盘反馈'], '检查 ' + key + ' 手势触发位置、尺寸和退场时点。', [
          evidence(spine, '"' + stem + '"]', '手势文件映射'),
          m('gesture("' + key + '"', '棋盘事件'),
        ])
    }
    if (p.endsWith('.ogg') && !p.startsWith(sound + 'rank_')) {
      const logical = p.startsWith('assets/content/music/')
        ? 'assets/audio/bgm/' + basename(p)
        : p.replace('assets/content/audio/', 'assets/audio/')
      const ref = evidence(audio, logical, '"' + stem + '" 音频策略')
      if (ref)
        use(
          a.scenes,
          '音频策略已登记，具体事件是否触发待验证。',
          [ref, m('json("/audio-haptics.json")', '启动读取策略')],
          'derived-from-code',
          'unverified',
        )
    }
    if (p.startsWith(setting) && !mapping) warnings.push('设置图标没有对应映射 ' + p)
    if (p.startsWith(setting) && mapping) {
      const common = [
        mapping.ref,
        frameLoader,
        pack(setting + 'settings-icons.pac'),
        m('function drawSettingIcon', '按开关状态调整透明度与斜杠'),
      ]
      const kind = mapping.key.slice(7)
      if (['music', 'sound', 'voice', 'vibrate'].includes(kind)) {
        use(
          ['首页设置', '暂停面板'],
          '首页 64、暂停 110。关闭时两处均叠斜杠，仅首页淡化。' +
            (kind === 'music' ? '音乐另核对首次红点。' : ''),
          [
            ...common,
            m('["' + kind + '", "UI_', '开关类型 ' + kind),
            m('drawSettingIcon("setting" + kind', '暂停图标'),
            m('drawSettingsRow(tr(labelKey)', '首页列表'),
          ],
        )
      } else if (kind === 'automark')
        use(
          ['首页设置', '暂停面板', '自动标注说明'],
          '两处设置行 64，说明弹窗 200。核对可用、未开通与体验状态。',
          [
            ...common,
            m('drawAutoMarkRow(autoMarkTop', '首页设置'),
            m('drawAutoMarkRow(top+528', '暂停设置'),
            m("contain('settingautomark'", '说明弹窗'),
          ],
        )
      else if (kind === 'pattern')
        use(['暂停面板'], '仅玩法暂停显示图案开关。检查首次红点和切换后区域图案。', [
          ...common,
          m('drawSettingsRow(patternLabel', '图案模式开关'),
        ])
    }
    if (p.includes('/game/pattern_icon/')) {
      const name = stem.slice(8),
        slot = patterns.indexOf(name)
      if (slot !== -1)
        use(
          ['棋盘与工具', '提示画面'],
          '颜色槽 ' + slot + '（从 0 开始），按最近调色板颜色取模，保留运行时染色及猫、叉号的覆盖层级。',
          [
            evidence(manifest, 'pattern_' + name + '.png', '反馈清单'),
            m('for (const item of manifest)', '按清单加载'),
            evidence(pattern, "'" + name + "'", '图案顺序 ' + name),
            evidence(pattern, 'slot % 12', '颜色槽索引'),
            m('if (!state.settings.pattern)', '设置开关'),
            m('patternForColor(background', '棋盘区域背景'),
            m('pattern: drawRegionPattern', '传给提示视图'),
            evidence(script('hint-view'), 'pattern(k, b)', '提示临时格'),
          ],
          'derived-from-code',
        )
    }
    if (p.startsWith(rank)) {
      const layers = evidence(spine, '["RankBoxesDown", "RankBoxesUp"]', '排行榜上下层骨架入口')
      if (p === gift)
        use(
          ['排行榜前三名', '赛季领奖'],
          '第 1 至 3 名依次为 Purple、Blue、Green。榜面 Appear、Idle、Click，领奖 Appear、Idle、Open。上下层一起验证。',
          [
            layers,
            evidence(spine, '["Purple", "Blue", "Green"]', '三色皮肤顺序'),
            evidence(spine, 'place - 1', '名次映射'),
            m('rankBoxes?.playClick', '点击预览'),
            m('rankBoxes.playGift', '领奖回调'),
            evidence(seq, "p.place, 'Open'", '开箱'),
            evidence(script('rank-sequence-view'), 'rankBoxes?.drawGift', '领奖绘制'),
          ],
        )
      else if (/^RankBox(Blue|Green|Gold)?$/.test(stem))
        use(
          [],
          '当前榜单加载共用骨架。独立配色保留作参考，不计入默认制作清单。',
          [layers, m('loadRankBoxes(ctx)', '当前榜单加载入口')],
          'derived-from-code',
          'superseded',
        )
    }
    if (p.endsWith('/ui_box01/Box_01.png'))
      use(['签到第七天', '签到礼包'], '上下层同步，检查日历槽位和领奖两种比例。', [
        evidence(spine, '["Box_Down", "Box_Up"]', '签到双层套件'),
        m('drawStreakSlotChest(x', '第七天格子'),
        m('drawStreakRewardChest((', '奖励画面'),
      ])
    if (p.startsWith(sound + 'rank_')) {
      const flight = stem.match(/^rank_fish_collect_([1-3])$/)
      const box = stem.startsWith('rank_box')
      use(
        [box ? '赛季领奖' : '排行榜分数变化'],
        flight
          ? '鱼干飞入第 ' + flight[1] + ' 声，按剩余生命触发。'
          : box
            ? '礼盒出现和开启时对照动画时点。'
            : '核对计数或名次升降时点。',
        [
          evidence(seq, flight ? "'rank_fish_collect_' + (i + 1)" : "'" + stem + "'", '事件触发'),
          evidence('assets/content/home/audio-haptics.json', stem + '.ogg', '音频路径'),
        ],
        flight ? 'derived-from-code' : 'code-verified',
      )
    }
    if (
      p.startsWith('assets/content/profile/sprites/avatars/') ||
      p.includes('/sprites/profile/frames/')
    ) {
      const avatar = stem.startsWith('head_'),
        id = Number(stem.split('_').slice(1).join('_'))
      const active = avatar ? avatars.includes(id) || id === 0 : frames.includes(id)
      const refs = [
        evidence(profile, avatar ? 'PROFILE_AVATAR_IDS =' : 'PROFILE_FRAME_IDS =', '可用编号'),
        m(avatar ? 'paths["avatar" + id]' : 'paths["profileframe" + id]', '按编号生成路径'),
        evidence(
          packs,
          avatar ? "return 'profile';" : "relative.startsWith('profile/frames/')",
          '资源分包',
        ),
      ]
      if (active)
        use(
          ['资料页', '首页头像', '排行榜'],
          avatar
            ? id === 0
              ? '头像底图。'
              : '头像编号 ' + id + '，榜单对手复用当前头像集合。'
            : '经典框 ' + id + '，榜单仅玩家自己使用。',
          [
            ...refs,
            m('drawProfileAvatar(state.profile.avatar', '首页头像'),
            m('drawProfileAvatar(selected', '排行榜复用'),
          ],
          'derived-from-code',
        )
      else if (frames.length && !avatar)
        use(
          [],
          '不在当前经典头像框编号内。仅排除资料页自动加载，其他入口待核。',
          refs,
          'derived-from-code',
          'unverified',
        )
    }
    if (p.includes('/rank_activity/avatars/') && avatars.length)
      use(
        [],
        '榜单对手映射到资料页的 9–16 号头像。此目录同名图片未在该入口使用，其他用途待核。',
        [
          m('isPlayer ? avatar : PROFILE_AVATAR_IDS', '榜单头像取值'),
          m('paths["avatar" + id]', '头像目录'),
        ],
        'derived-from-code',
        'unverified',
      )
    if (mapping && p.includes('/rank_activity/')) {
      const offline = p.includes('/rank_activity_offline_page/')
      use(
        [offline ? '排行榜断网' : '排行榜'],
        '映射 ' + mapping.key + '，随榜面加载，具体绘制状态待验证。',
        [mapping.ref, m('sprite[k].startsWith("rank_activity/")', '榜单批量加载')],
        'derived-from-code',
      )
    }
    if (mapping && p.endsWith('/home/fish_full.png'))
      use(['棋盘与工具', '生命警告'], '有生命时绘制鱼干，空槽由程序绘制。', [
        mapping.ref,
        m('assets["fish-life"]', '生命图标'),
        m('drawLifeFish(firstHeartX', '状态栏'),
      ])
    if (
      mapping &&
      [
        'hud-challenge-fish',
        'hud-leaderboard-podium',
        'home-entry-disc',
        'home-entry-plaque',
        'hud-reward-alert',
      ].includes(mapping.key)
    )
      use(['启动与首页'], '首页入口与奖励提示。', [mapping.ref, m('"' + mapping.key + '"', '首页绘制')])
    if (mapping?.key === 'home-checkin')
      use(['启动与首页'], '首页签到入口。', [mapping.ref, m("contain('home-checkin'", '入口绘制')])
    if (mapping?.key === 'rankentry')
      use(['进度排行榜占位'], '平台排行榜不可用时绘制占位图。', [
        mapping.ref,
        m("contain('rankentry'", '平台排行占位'),
      ])
    else if (mapping && p.includes('/home/rank/'))
      use(
        ['排行榜入口'],
        '登记在资源映射中，离线与在线入口实际可达性待验证。',
        [mapping.ref, evidence(script('rank-offline-view'), 'image("rankentry', '在线状态后缀')],
        'derived-from-code',
        'unverified',
      )
    if (mapping && mapping.key === 'info')
      use(
        ['排行榜'],
        '榜面说明按钮。',
        [mapping.ref, m('"back", "info", "rankflow"', '排行榜加载说明按钮')],
        'derived-from-code',
      )
    for (const key of ['rankstar', 'rankflow']) {
      if (
        !p.includes('/textures/') ||
        !source.includes('paths.' + key + ' = "/assets/effect/texture/' + p.split('/textures/')[1] + '"')
      )
        continue
      use(key === 'rankstar' ? ['排行榜', '赛季领奖'] : ['排行榜'], '榜面动态效果。', [
        m('paths.' + key + ' =', '特效加载'),
        m('"' + key + '"', '榜面绘制'),
      ])
    }
    for (const v of textures.filter((v) => matchesAsset(v) === p)) {
      use(
        ['排行榜说明'],
        p === illustration ? '说明页静态礼盒应与排行榜皮肤对照。' : '说明页按节点贴图加载。',
        [
          evidence(guide, '"texture": "' + v + '"', '说明页节点'),
          m('guide.data.textures.map', '批量加载说明页'),
          evidence(script('rank-guide'), "image('rankGuide:' + node.texture", '说明页渲染'),
        ],
      )
    }
    if (mapping && ['ranktitle', 'rankfish', 'rankfish2', 'back', 'info'].includes(mapping.key)) {
      use(['排行榜断网'], '断网提示也使用此资源。', [
        evidence(script('rank-offline-view'), '"' + mapping.key + '"', '断网布局'),
        m('drawRankOffline({', '断网入口'),
      ])
    }
    if (a.references.length === 0 && mapping && a.family !== '玩法道具') {
      use(
        [],
        '发现别名 ' + mapping.key + '，仍需验证调用场景。',
        [mapping.ref],
        'derived-from-code',
        'unverified',
      )
      a.scenes = assetsLegacy.get(a.id)
    }
  }
  connect(byId('streak-paw'), byId('streak-rays'), 'assets/content/streak/spine/ui_box01/Box_01.png')
  connect(gift, illustration, sound + 'rank_box_open.ogg', sound + 'rank_box_appear.ogg')
  for (const name of patterns)
    connect(setting + 'icon_pattern.png', matchesAsset('game/pattern_icon/pattern_' + name + '.png'))
  connect(...['music', 'sound', 'voice', 'vibrate'].map((k) => byId('setting' + k)))
  // These checks only exclude specific consumers. They never assert a resource is globally unused.
  for (const a of assets.filter((a) => a.unlisted && a.status === 'unverified')) {
    const file = a.path
    const stem = fileStem(file)
    function review(reason, note, refs) {
      if (!refs.length || refs.some((x) => !x)) return
      a.review = reason
      a.usage = note
      a.evidence = note
      a.references.push(...refs)
      a.grade = 'derived-from-code'
      a.source = '代码推导'
      a.scenes = []
    }
    if (file.includes('/rank_activity/avatars/') && a.references.length) a.review = '编号或目录不匹配'
    else if (file.includes('/sprites/profile/frames/') && a.references.length)
      a.review = '编号或目录不匹配'
    else if (
      file.includes('/sprites/rank_activity/') &&
      !spriteKeys.has(file) &&
      !textures.some((t) => matchesAsset(t) === file) &&
      !source.includes('rank_activity/' + stem)
    ) {
      review(
        '未命中当前清单',
        '核对榜面别名、排行榜说明贴图和断网布局，未命中当前加载清单。保留文件，其他动态入口待核。',
        [
          m('sprite[k].startsWith("rank_activity/")', '榜面按已登记别名加载'),
          m('guide.data.textures.map', '说明页按节点贴图加载'),
          evidence(script('rank-offline-view'), 'function drawRankOffline', '断网页入口'),
        ],
      )
    } else if (file.includes('/home/rank/') && !source.includes('drawRankHomeEntry')) {
      review('旧入口映射', '旧入口函数仍有图片映射。当前首页绘制挑战赛徽章，未发现主流程调用旧入口。', [
        evidence(script('rank-offline-view'), 'function drawRankHomeEntry', '旧入口绘制函数'),
        m('homeEntryBadge(challengeX', '现行挑战入口'),
      ])
    } else if (file.endsWith('/challenge-entry.png') && spriteKeys.get(file)?.key === 'home-challenge') {
      review(
        '预加载待核对',
        '首页预加载包含 home-challenge，挑战赛入口绘制使用另一张鱼干图。加载记录不能确定该图片显示过。',
        [
          m('return [...homeHudKeys, "home-challenge"', '首页预加载'),
          m('homeEntryBadge(challengeX', '当前入口'),
          m(' : "hud-challenge-fish"', '当前鱼干徽章'),
        ],
      )
    } else if (
      ['hud-pause', 'icon_pause', 'hud-settings-six-tooth'].includes(stem) &&
      !spriteKeys.has(file)
    ) {
      const pause = stem.includes('pause')
      review(
        '当前控件由程序绘制',
        '当前' + (pause ? '暂停' : '设置') + '入口由程序绘制。核对其他入口前保留旧图。',
        [
          m(pause ? 'drawActionControl(ctx,pauseX' : 'drawActionControl(ctx,settingsX', '当前入口'),
          evidence(
            script('flat-control'),
            pause ? "if(kind==='pause')" : 'for(let i=0;i<6;i++)',
            '绘制图形',
          ),
        ],
      )
    } else if (stem === 'et_rank_interface_flow_mask' && !source.includes(stem)) {
      review('未命中当前清单', '榜面流光直接绘制主纹理，未找到本遮罩的独立加载路径。', [
        m('paths.rankflow =', '流光纹理映射'),
        m('image("rankflow"', '流光绘制'),
      ])
    } else if (file.includes('/home/sprites/home/') && !spriteKeys.has(file) && !source.includes(stem)) {
      review('未命中当前清单', '未命中首页 HUD、首页预加载及别名表。保留文件，其他入口待核。', [
        m('const homeHudKeys =', '首页 HUD'),
        m('const homeKeys =', '首页图片集'),
      ])
    }
  }
  // Track explicitly loaded pairs. An extra atlas may be an authoring artifact.
  const allFiles = new Set(assets.flatMap((a) => a.files.map((x) => x.path)))
  for (const a of assets) {
    if (
      a.type === '动画文件' &&
      a.path.endsWith('.skel') &&
      !allFiles.has(a.path.slice(0, -5) + '.atlas')
    )
      audit.orphan.push(a.path + ' → 缺少图集')
    if (a.unlisted && !a.references.length) {
      a.usage = '在本轮已解析的映射与配置中未找到可确认的使用位置，仍需检查动态引用。'
      a.scenes = []
    }
  }
  for (const [parent, page, layers] of [
    [rank, 'RankBoxes.png', ['RankBoxesDown', 'RankBoxesUp']],
    ['assets/content/streak/spine/ui_box01/', 'Box_01.png', ['Box_Down', 'Box_Up']],
  ]) {
    const bundle = byPath.get(parent + page)
    for (const layer of layers) {
      if (!read(spine).includes('"' + layer + '"')) continue
      for (const ext of ['.atlas', '.skel']) {
        const file = parent + layer + ext
        if (!bundle?.files.some((part) => part.path === file)) {
          audit.orphan.push(file + ' → 未关联 ' + page)
          if (bundle) bundle.status = 'unverified'
        }
      }
    }
  }
  for (const from of audit.missing) {
    const oldHead = from.match(/^assets\/content\/home\/sprites\/profile\/avatars\/head_(\d{4})\.png$/)
    const fish = from === 'assets/content/gameplay/sprites/game/fish_full.png'
    const target = fish
      ? byPath.get(byId('fish-life'))
      : oldHead
        ? byPath.get(matchesAsset('profile/avatars/' + basename(from)))
        : null
    if (
      !target ||
      target.status !== 'active' ||
      (fish && target.files[0].uuid !== 'c3fc6bdd-7df2-42a6-b28b-01038e08505b')
    )
      continue
    audit.moves.push({
      from,
      to: target.path,
      id: target.id,
      reason: fish
        ? '与旧 .meta 的 UUID 一致，当前别名 fish-life'
        : '按头像编号和当前分包对应，仅确认用途，未证明同一文件',
    })
  }
  audit.unresolved = audit.missing.filter((path) => !audit.moves.some((x) => x.from === path))
}
