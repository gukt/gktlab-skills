import { media, type Asset } from '../types'

// Static examples of the Cocos drawing routines. Never use these as production inputs.
const palette = ['#aed994', '#fab4d0', '#e4bb49', '#a7bfd7']
const rules = {
  'code-rule-diagram-color': {
    blocked: [0, 1, 3, 6],
    colors: ['#a48cc8', '#b99bd0', '#d8e3c8'],
    cells: '002012022',
  },
  'code-rule-diagram-line': {
    blocked: [1, 3, 5, 7],
    colors: ['#84a6c6', '#a9bdcf', '#e8dbcd'],
    cells: '202010202',
  },
  'code-rule-diagram-touch': {
    blocked: [0, 1, 2, 3, 5, 6, 7, 8],
    colors: ['#9bbba8', '#d6a281', '#a991bd'],
    cells: '001011222',
  },
}

// The white mark uses BoardMotion's two rounded bars. The hollow one
// follows generated/cell-mark.ts, including the dark rim behind the white edge.
function Marks() {
  const outline =
    'M-7.5 -11.7 L0 -4.2 7.5 -11.7 11.7 -7.5 4.2 0 11.7 7.5 7.5 11.7 0 4.2 -7.5 11.7 -11.7 7.5 -4.2 0 -11.7 -7.5Z'
  return (
    <>
      <g transform="translate(28 50) rotate(45)" fill="white">
        <rect x="-4" y="-22" width="8" height="44" rx="4" />
        <rect x="-22" y="-4" width="44" height="8" rx="4" />
      </g>
      <g transform="translate(73 50) scale(1.35)" fill="none" strokeLinejoin="round">
        <path d={outline} stroke="#5b392b" strokeOpacity=".85" strokeWidth="6" />
        <path d={outline} stroke="white" strokeWidth="4" />
      </g>
    </>
  )
}

export default function MeowdokuSample({ id, assets }: { id: string; assets: Asset[] }) {
  // Use the same sprites as main.ts, resolved through the catalog's versioned media URLs.
  function sprite(file: string, x: number, y: number, size: number) {
    const image = assets.find(
      (a) => a.path.endsWith('/' + file + '.png') && a.type === '图片' && a.status !== 'deleted',
    )
    return image && <image href={media(image)} x={x} y={y} width={size} height={size} />
  }
  if (Object.hasOwn(rules, id)) {
    const { blocked, colors, cells } = rules[id as keyof typeof rules]
    return Array.from(cells, (color, i) => (
      <g key={i} transform={`translate(${1 + (i % 3) * 33} ${1 + Math.floor(i / 3) * 33})`}>
        <rect width="31" height="31" rx="4" fill={colors[Number(color)]} />
        {i === 4
          ? sprite('cat_face', 2, 2, 27)
          : blocked.includes(i) && sprite('icon_mark_white', 7, 7, 17)}
      </g>
    ))
  }
  switch (id) {
    case 'code-board':
      return (
        <>
          <rect width="100" height="100" fill="#fffaf5" rx="6" />
          {Array.from('0001001122132233', (color, i) => (
            <rect
              key={i}
              x={1.5 + (i % 4) * 24.5}
              y={1.5 + Math.floor(i / 4) * 24.5}
              width="23.5"
              height="23.5"
              rx="2.6"
              fill={palette[Number(color)]}
            />
          ))}
        </>
      )
    case 'code-cross':
      return <Marks />
    case 'code-hint-frame':
      // generated/hint-view.ts, pulse peak with two layers.
      return [
        [0.19, 0.055],
        [0.1, 0.16],
        [0.034, 1],
      ].map(([width, alpha]) => (
        <rect
          key={width}
          x="9"
          y="9"
          width="82"
          height="82"
          rx="7.92"
          fill="none"
          stroke="#ffe100"
          strokeWidth={88 * width}
          strokeOpacity={1 - (1 - alpha) ** 2}
        />
      ))
    case 'code-cross-out':
      // tool-view.ts draws the descent and impact sequentially.
      return (
        <>
          {sprite('icon_tool_mark_golden_x', 4, 26, 44)}
          <circle
            cx="74"
            cy="50"
            r="21"
            stroke="#ffbb49"
            strokeOpacity=".85"
            strokeWidth="2.8"
            fill="none"
          />
          {sprite('icon_mark_white', 57, 33, 34)}
        </>
      )
    case 'code-cat-progress-dot':
      return <circle cx="50" cy="50" r="33" fill={palette[0]} stroke="white" strokeWidth="6" />
    case 'code-progress':
      return (
        <>
          <rect x="2" y="57" width="96" height="7" rx="3.5" fill="#ded6ce" />
          <rect x="3" y="58" width="62" height="5" rx="2.5" fill="#f19320" />
          {sprite('cat_face', 52, 33, 26)}
        </>
      )
    case 'code-button':
      return (
        <>
          <rect x="2" y="17" width="96" height="66" rx="10" fill="#fffbf7" stroke="#e3d3c0" />
          <rect x="11" y="40" width="78" height="25" rx="12.5" fill="#fb9917" />
          <text x="50" y="56" fontSize="10" textAnchor="middle" fill="white">
            开始游戏
          </text>
        </>
      )
    case 'code-hard-tag':
    case 'code-super-hard-tag':
      return (
        <g
          transform="translate(1 35) scale(.126)"
          color={id === 'code-hard-tag' ? '#e04c4c' : '#e954d8'}
        >
          <rect
            x="6"
            y="62"
            width="764"
            height="172"
            rx="86"
            fill="none"
            stroke="currentColor"
            strokeWidth="11.4"
          />
          <path
            d="M214 56Q228 56 228 42V28Q228 0 256 0H520Q548 0 548 28V42Q548 56 562 56V64H214Z"
            fill="currentColor"
          />
        </g>
      )
    case 'code-streak-main-button':
      return (
        <>
          <rect x="2" y="42" width="96" height="23" rx="11.5" fill="#eaa34b44" />
          <rect x="3" y="38" width="94" height="22" rx="11" fill="#f99623" />
        </>
      )
    case 'code-streak-best':
      return <rect x="2" y="39" width="96" height="22" rx="11" fill="white" />
    case 'code-streak-dot':
      return (
        <>
          <circle cx="50" cy="54" r="36" fill="#f0932066" />
          <circle cx="50" cy="49" r="35" fill="#f99623" />
        </>
      )
    case 'code-settings-red-dot':
      return (
        <>
          <circle cx="50" cy="50" r="32" fill="#f34f4f22" />
          <circle cx="50" cy="48" r="26" fill="#f34f4f" />
        </>
      )
    case 'code-switch':
      return (
        <>
          {[true, false].map((on, i) => (
            <g key={i} transform={`translate(18 ${18 + 36 * i})`}>
              <rect width="64" height="27" rx="13.5" fill={on ? '#46b453' : '#cdbcab'} />
              <circle cx={on ? 50 : 14} cy="13.5" r="11" fill="white" />
            </g>
          ))}
        </>
      )
    case 'code-confetti':
      return Array.from({ length: 27 }, (_, i) => (
        <rect
          key={i}
          width="5"
          height="9"
          rx="1"
          fill={['#ffcf65', '#ef98b9', '#b19df9', '#8fdcca'][i % 4]}
          transform={`translate(${10 + ((i * 31) % 80)} ${10 + ((i * 19) % 80)}) rotate(${i * 17})`}
        />
      ))
    default:
      return (
        <text x="50" y="55" textAnchor="middle" fontSize="14">
          程序绘制
        </text>
      )
  }
}
