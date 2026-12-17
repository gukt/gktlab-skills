// Use from the current Agent's shell. Never spawn a second agent or read its credentials.
import fs from 'node:fs'
import { parseArgs } from 'node:util'
const {
  values,
  positionals: [kind = 'list', id, key, value],
} = parseArgs({ allowPositionals: true, options: { port: { type: 'string', default: '4188' } } })
const port = Number(values.port)
try {
  if (!Number.isInteger(port) || port < 1 || port > 65535) throw Error('无效端口')
  const origin = 'http://127.0.0.1:' + port
  const action = { kind, id }
  if (kind === 'submit') {
    if (!value || fs.statSync(value).size > 8388608) throw Error('需要候选 PNG，最大 8 MiB')
    action.image = fs.readFileSync(value).toString('base64')
  }
  if (kind === 'submit' || kind === 'release') action.claim = key
  if (kind === 'note') {
    action.inputHash = key
    action.note = value
  }
  const res = await fetch(origin + '/api/session', {
    method: 'POST',
    redirect: 'error',
    headers: { Origin: origin, 'Content-Type': 'application/json' },
    body: JSON.stringify({ action }),
  })
  const data = await res.json()
  if (!res.ok) throw Error(data.error)
  console.log(JSON.stringify(data, null, 2))
} catch (e) {
  console.error(e.message)
  process.exitCode = 1
}
