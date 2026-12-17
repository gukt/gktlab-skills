// Only this adapter knows the legacy gallery, the game's vocabulary and its use sites.
import { existsSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
export const gameDirectory = 'game'
const pilot = {
  icon_tool_locate_m01: ['放猫', '第 3 关解锁', '签到礼包', '排行榜奖励'],
  icon_hint_lamp: ['提示', '第 5 关解锁', '教程', '签到礼包', '排行榜奖励'],
  icon_tool_mark_golden_x: ['排除', '第 21 关解锁', '棋盘落印'],
}
export const guide = {
  玩法道具:
    '以现用三件套为对照。保留暖棕轮廓、左上高光、透明留白与柔和体积感。排除图标在工具栏较小，不要把三张图强行拉齐。区分金叉和格内白叉。',
  设置图标:
    '沿用暖棕色和圆角，比较六件的笔画重量。在 64 和 110 设计尺寸下核对开关。淡化、斜杠和红点由程序叠加，图中不烘焙。',
  棋盘标记: '保留棋盘颜色映射和标记语义。对照教程、主棋盘和提示预览，核对落印结束后的叉号大小。',
  棋盘图案:
    '保留十二种图案与颜色槽顺序和透明底，沿用运行时染色。小格并排应可辨别，不压过猫和标记。',
  猫咪形象:
    '猫脸、耳朵、额头花纹和眼距需呼应。先看单格和多猫并排，再看反馈表情。骨骼贴图需配合动作验收。',
  界面控件: '对照设置、暂停与返回图形的线条和留白。保留文字、安全区、状态叠层和点击范围。',
  首页与品牌: '以当前首页的字体和色温为基准，保持标题、主操作与次要入口的层级。',
  生命与货币: '区分生命、积分与货币。检查小尺寸、最后一命和空槽的轮廓差异。',
  头像与边框: '头像在圆形遮罩下检查眼睛位置与留白。边框需兼容已保存的头像和名次标识。',
  排行榜: '保留名次语义和玩家自己的高亮。分别核对榜面、说明、结算与断网状态。',
  奖励与礼盒: '以实际加载的皮肤和上下层骨架为准。检查开合接缝和动作时点，留存配色不当作现行参考。',
  反馈与特效: '以棋盘可读性为先，检查透明边缘、叠加亮度和动效消退时点。',
  教学与引导: '保留手势指向、遮罩开口和步骤信息。检查长文案与小屏。',
  数字与文字: '保留已确认字体、字宽和基线。检查连续数字、长文案和本地化。',
  启动与图标: '核对启动背景裁切和各尺寸图标安全边距。',
  声音: '仅盘点声音及关联场景，视觉批次保留原音效及触发时点。',
  待分类: '先确认用途、使用位置和是否仍在加载。',
}
export const baseRule =
  '保留当前 2D 画风、视角、比例和明暗层次，只调整单项造型与细节。沿用已确认的字体、布局、玩法颜色、状态含义与触控区域。先把同组素材放在一起比较，再看真实大小的首页、棋盘、弹窗和奖励画面。避免增加厚重立体感、强反光或干扰棋盘的装饰。'
export const checks = {
  玩法工具栏:
    '锁定、可用、库存为零。三件在 164 圆底上的设计尺寸依次为 108、108、83.6，检查数字及补充角标。',
  道具补充与奖励: '物品、次数、飞行目标和库存类型一致。',
  签到礼包: '放猫、提示按 220 的设计尺寸并排，比较大小和高光。',
  排行榜奖励: '核对提示与放猫奖励，留意 toolcat 别名。',
  教程: '提示灯泡与手势没有遮挡。',
  棋盘落印: '金叉落下后与普通标记等大，最多三格，无可排除格时补放猫。',
  暂停面板: '开关、斜杠与红点在明暗两态均可辨。',
  棋盘与工具: '缩小到实际格子大小检查对比度和辨识度。',
}
function family(path, legacy) {
  if (path.startsWith('native/')) return '启动与图标'
  if (/\.ogg$/i.test(path)) return '声音'
  if (/\.ttf$|score_font/.test(path)) return '数字与文字'
  if (/\/pattern_icon\//.test(path)) return '棋盘图案'
  if (/settings\/sprites\/icon_/.test(path)) return '设置图标'
  if (/ui_box|tier3_box|daily_streak|\/streak\//.test(path)) return '奖励与礼盒'
  if (/avatars|\/frames\/|avatar[-_]frame/.test(path)) return '头像与边框'
  if (/rank_activity|\/rank\//.test(path)) return '排行榜'
  if (/cat_face|mascot|ui_cat_icon|depleted_cat|tool_cat|victory-smile/.test(path))
    return '猫咪形象'
  if (/mark_white/.test(path)) return '棋盘标记'
  if (/fish|coin/.test(path)) return '生命与货币'
  if (/\/common\/|settings|\/profile\/|lock\.png/.test(path)) return '界面控件'
  if (/\/home\//.test(path)) return '首页与品牌'
  if (/feedback|\/settlement\/|entry-|ad_play|mark_white|progress/.test(path)) return '反馈与特效'
  if (/tutorial|guide/.test(path)) return '教学与引导'
  return (
    {
      核心猫形象: '猫咪形象',
      品牌与底纹: '首页与品牌',
      工具与规则: '教学与引导',
      按钮与控件: '界面控件',
      签到与奖励: '奖励与礼盒',
      鱼干与生命: '生命与货币',
      光效与手势: '反馈与特效',
      图案与数字: '数字与文字',
    }[legacy] || '待分类'
  )
}
export function legacyGallery(root) {
  const path = join(root, 'tools/art/gallery-data.js')
  if (!existsSync(path)) return { assets: [], audit: { missingOnDisk: [] } }
  return JSON.parse(
    readFileSync(path, 'utf8')
      .replace(/^\s*window\.ATLAS_DATA\s*=\s*/, '')
      .replace(/;\s*$/, ''),
  )
}
export function describe(path, old, stem) {
  const tool =
    path.startsWith('assets/content/gameplay/sprites/game/') &&
    Object.hasOwn(pilot, stem) &&
    pilot[stem]
  if (tool)
    return {
      name: tool[0],
      family: '玩法道具',
      scenes: ['玩法工具栏', '道具补充与奖励', ...tool.slice(1)],
      source: '源码核对',
      evidence:
        'assets/scripts/generated/ 下的 main.ts、tool-unlocks.ts、tool-view.ts、tutorial-view.ts',
    }
  const group = ['code-board', 'code-cross', 'code-hint-frame', 'code-cross-out'].includes(old?.id)
    ? '棋盘标记'
    : family(path, old?.family)
  let scenes = old?.pages || []
  if (group === '设置图标')
    scenes = ['暂停面板', ...(/auto_mark|pattern/.test(stem) ? [] : ['首页设置'])]
  if (group === '棋盘图案') scenes = ['棋盘与工具', '提示画面']
  if (group === '排行榜') scenes = ['排行榜']
  if (group === '首页与品牌') scenes = ['启动与首页']
  if (group === '启动与图标') scenes = ['原生启动与图标']
  if (stem === 'RankBoxes') scenes = ['排行榜', '赛季领奖']
  if (/^RankBox/.test(stem))
    return {
      name: stem === 'RankBoxes' ? '三色礼盒 · 共用皮肤' : stem + ' · 留存版',
      family: group,
      scenes: stem === 'RankBoxes' ? scenes : [],
      source: '图鉴线索',
      evidence: 'assets/scripts/SpineView.ts 的 loadRankBoxes 加载共用皮肤。留存版仅作制作参考。',
    }
  const controls = {
    icon_music: '音乐',
    icon_sound: '音效',
    icon_people: '语音',
    icon_vibrate: '振动',
    icon_pattern: '图案',
    icon_auto_mark: '自动标注',
  }
  return {
    name: Object.hasOwn(controls, stem) ? controls[stem] : old?.name || stem,
    family: group,
    scenes,
    source: old ? '图鉴线索' : '路径推断',
    evidence: old ? '历史图鉴，使用状态待复核' : '根据当前文件归类，使用状态待复核',
  }
}

export { inventory } from './meowdoku-usage.mjs'
export const name = '猫咪怎么摆'
export const directories = ['assets/content', 'native/engine']
export const capture = async (root) => (await import('./meowdoku-capture.mjs')).capture(root)
export const refs = [
  'icon_tool_locate_m01',
  'icon_hint_lamp',
  'icon_tool_mark_golden_x',
  'cat_face',
  'fish_depleted_cat',
  'icon_music',
  'icon_sound',
  'icon_vibrate',
  'pattern_paw',
  'pattern_heart',
  'pattern_acorn',
  'fish_full',
  'hud-paw-coin',
  'hud-tabby-mascot',
  'title-logo',
  'htp_tier3_box',
  'paw',
  'icon_settings',
  'icon_back',
  'award_podium_gold',
  'rank_badge_silver',
  'rank_badge_bronze',
  'rank_badge_gold',
  'icon_mark_white',
  'hud-pause',
  'frame_0001',
  'frame_0002',
  'frame_0003',
]

export function sortAssets(assets) {
  const order = ['放猫', '提示', '排除']
  const tools = assets
    .filter((a) => a.family === '玩法道具')
    .sort((a, b) => order.indexOf(a.name) - order.indexOf(b.name))
  assets.splice(0, assets.length, ...tools, ...assets.filter((a) => a.family !== '玩法道具'))
}
