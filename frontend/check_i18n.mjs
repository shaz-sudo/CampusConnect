// Verifies every language defines exactly the same text keys/array lengths. Run: node check_i18n.mjs
import { L } from './src/context/i18n.js'
import { P } from './src/context/pages_i18n.js'
const shape = v => Array.isArray(v) ? `[${v.length}:${v.map(shape).join('|')}]` : v && typeof v === 'object' ? `{${Object.keys(v).sort().map(k => k + shape(v[k])).join(',')}}` : (typeof v === 'string' && v.trim() ? 's' : 'EMPTY')
let bad = 0
for (const [name, obj] of [['L', L], ['P', P]]) for (const l of ['hi', 'kn']) if (shape(obj.en) !== shape(obj[l])) { console.error(`MISMATCH ${name}.${l}`); bad++ }
console.log(bad ? 'FAIL' : 'i18n parity OK'); process.exit(bad ? 1 : 0)
