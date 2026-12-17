import fs from 'node:fs'
import { defaultRoot } from '../src/default-project.mjs'
import { load } from '../src/project.mjs'
import { adapterFor } from '../src/adapters/index.mjs'

const root = fs.realpathSync(process.argv[2] || defaultRoot)
const { capture } = adapterFor(load(root).project.adapter)
if (!capture) throw Error('此项目尚未接入实景采集')
await capture(root)
