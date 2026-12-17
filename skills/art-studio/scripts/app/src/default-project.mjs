import { fileURLToPath } from 'node:url'

export const defaultRoot =
  process.env.GKTLAB_DEFAULT_PROJECT ||
  fileURLToPath(new URL('../../../../../../108-meowdoku', import.meta.url))
