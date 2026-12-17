export type Part = {
  path: string
  size: [number, number] | null
  hash: string
  bytes: number
  uuid: string | null
  metaHash: string | null
}
export type Ref = {
  id: string
  path: string
  name: string
  type: string
  files: Part[]
  fingerprint: string
}
export type Asset = Ref & {
  family: string
  source: string
  evidence: string
  unlisted: boolean
  scenes: string[]
  size: [number, number] | null
  grade: string
  status: 'active' | 'superseded' | 'void' | 'deleted' | 'unverified'
  references: { file: string; line: number; note: string }[]
  links: string[]
  usage: string
  review?: string
  pending: boolean
}
export type Rule = { content: string; version: number; approved: boolean }
export type Family = Rule & {
  name: string
  refs: Ref[]
  held?: { id: string; name: string }[]
  stale: boolean
}
export type Task = {
  id: string
  title: string
  status: string
  stale: boolean
  goal: string
  created: string
  data: {
    companions?: Ref[]
    context?: Proof
    global: Rule
    family: Family
    targets: Asset[]
    checks: { name: string; note: string }[]
  }
}
export type Audit = {
  files: number
  unlisted: string[]
  missing: string[]
  orphan: string[]
  moves: { from: string; to: string; id: string; reason: string }[]
  unresolved: string[]
  warnings: string[]
}
export type Model = {
  name: string
  adapter: string
  storageKey: string
  hasLegacyGallery: boolean
  canCapture: boolean
  token: string
  assets: Asset[]
  families: Family[]
  global: Rule
  tasks: Task[]
  proof: Proof
  groups: Group[]
  audit: Audit
}
export type Save = (action: Record<string, unknown>) => Promise<void>
export type LibraryProps = {
  chosen: string[]
  setChosen: import('react').Dispatch<import('react').SetStateAction<string[]>>
  visible: number
  setVisible: import('react').Dispatch<import('react').SetStateAction<number>>
  model: Model
  params: URLSearchParams
  navigate: (params: URLSearchParams, replace?: boolean) => void
  save: Save
  onTask: (ids: string[]) => void
  onRule: (family: string) => void
  onCompare: (items: Asset[]) => void
}
export const media = (a: Ref) =>
  '/media?id=' + encodeURIComponent(a.id) + '&v=' + a.files.find((f) => f.path === a.path)?.hash
export type Scene = { key: string; name: string; hash: string; ids: string[] }
export type Proof = {
  status: string
  build?: string
  viewport?: { width: number; height: number }
  scenes: Scene[]
}
export type Group = {
  key: string
  family: string
  type: string
  method: string
  base?: string
  ids: string[]
  known: string[]
  hold: string[]
  scenes: string[]
  also: string[]
  blockers: string[]
}
