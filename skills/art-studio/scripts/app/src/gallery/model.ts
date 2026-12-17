export interface File {
  path: string
  sha256?: string
  size?: number
  role?: string
}
export interface ObjectRecord {
  id: string
  type: string
  origin: string
  object_id?: string
  outputs?: File[]
  errors?: string[]
  field_path?: string
  field_status?: string
  raw_path?: string
  decode_status?: string
}
export interface Asset extends ObjectRecord, File {
  title: string
  recordKind?: string
  star?: number
  gap?: number
}
export interface Capture extends Asset {
  device: string
  build: string
  capture_receipt: string
  batch: string
}
export interface Relation {
  id: string
  field: string
  occurrences: string
  evidence: string
}
export interface Usage {
  asset_id: string
  build: string
  scene: string
  evidence: string
  confidence: string
  source_path: string
}
export type Annotation = { star?: boolean; note?: string; tags?: string }
export type Detail = {
  item: Asset | Capture
  annotation: Annotation
  incoming: Relation[]
  outgoing: Relation[]
  usage: Usage[]
}
export type Result = {
  items: Asset[]
  project: string
  total: number
  page: number
  build: string
  play: boolean
  types: { type: string; n: number }[]
  origins: string[]
}
