import {execFileSync} from 'node:child_process'
import {resolve} from 'node:path'
const [checkout,host,query,selection]=process.argv.slice(2)
if(!checkout||!host||!query)throw Error('Expected reviewed checkout, host, query and optional selected ID')
function cf(...args){
return JSON.parse(execFileSync(process.execPath,[resolve(checkout,'tooling/cli.mjs'),...args,'--json'],{encoding:'utf8',maxBuffer:4*1024*1024}))
}
const providers=cf('providers')
const results=cf('search',query).filter(m=>!['reference','deprecated'].includes(m.status))
if(!selection){
console.log(JSON.stringify({providers:providers.map(p=>p.id),matches:results.slice(0,10),total:results.length}))
}else{
if(!results.some(m=>m.id===selection))throw Error('Select one of the matching entries')
const options=['--dir',resolve(host)]
const info=cf('info',selection,...options)
if(!selection.includes('/')&&info.adapters?.react)options.push('--framework','react')
const plan=cf('add',selection,...options,'--dry-run')
console.log(JSON.stringify({id:selection,version:info.version,docs:info.docs,dependencies:plan.required??plan.dependencies,install:plan.install,conflicts:plan.conflicts,files:plan.changes.length}))
}
