import {h, btn, icon, api, state, main, heading, chip, select, notify, run, dialog, modal, download} from './ui.js'

const uses = [['search','Search'],['study','Study only'],['reference','Reference only']]
const signed = d => d.state.startsWith('approved-')
const flagged = d => Object.keys(d.flags || {}).map(Number)
const held = (doc,n) => doc.flags[n]?.includes('sensitive-pattern')
const passages = n => n === 1 ? 'passage' : 'passages'
const readyMessage = n => n+' '+passages(n)+' ready for semantic search.'
const label = d => signed(d) ? uses.find(u => 'approved-' + u[0] === d.state)[1]
  : ({pending:'Review',unstaged:'Run checks',invalid:'Needs attention',revoked:'Withdrawn',blocked:'Blocked'})[d.state]

function embeddingSettings(studyOnly = false) {
  const existing = state.embeddings
  const model = h('input',{value:existing?.model || state.defaultEmbeddingModel,maxLength:120,autoComplete:'off'})
  const study = h('input',{type:'checkbox',checked:studyOnly || !!existing?.study})
  const form = h('div','stack',
    h('label','field','Installed Ollama embedding model',model),
    h('label','row check',study,'Include approved study pages'),
    h('small','','Sends eligible passages across the library to Ollama on this computer. Semantic searches send your question to the same model. Changing models replaces the local vectors.'))
  return {form, settings:()=>({model:model.value.trim(),study:study.checked})}
}

function semanticPanel(searchable) {
  const info = state.embeddings
  const ready = info && info.count > 0 && info.count === info.eligible
  const label = info ? info.count+' of '+info.eligible+' eligible '+passages(info.eligible)+' · '+info.model+' · '+info.dimensions+' dimensions'
    : 'Find related passages even when your question uses different words.'
  const build = btn(info?'Update embeddings':'Create embeddings',()=>{
    const {form,settings} = embeddingSettings(!searchable)
    const start = btn('Build with Ollama',async()=>{
      start.textContent = 'Building embeddings…'
      try {
        const result = await api('embed',settings())
        dialog.close()
        await state.refresh()
        state.go('Library')
        notify(readyMessage(result.count))
      } finally { start.textContent = 'Build with Ollama' }
    },'btn primary','cpu')
    modal('Semantic search',form,start)
  },'btn','cpu')
  const ask = ready ? btn('Ask by meaning',()=>{
    state.scope = searchable?'semantic':'semantic-study'
    state.go('Chat')
    main.querySelector('textarea').focus()
  },'btn primary','Chat') : null
  return h('section','panel pad row spread semantic-panel',
    h('div','grow',h('strong','','Semantic search'),h('small','',label)),build,ask)
}

export function library() {
  const list = h('div','doc-list panel')
  const search = h('input',{type:'search',placeholder:'Filter by title or publisher', 'aria-label':'Filter library'})
  const filter = select('Review status',[['all','All sources'],['todo','Needs review'],['ok','Approved']],'all',draw)
  function draw() {
    const query = search.value.trim().toLowerCase()
    const docs = state.docs.filter(d => (d.title + ' ' + d.publisher).toLowerCase().includes(query)
      && (filter.value === 'all' || (filter.value === 'ok') === signed(d)))
    list.replaceChildren(...docs.map(d => {
      const summary = d.pages ? d.pages + (d.pages === 1 ? ' page · ' : ' pages · ') + flagged(d).length + ' flagged' : d.publisher
      const meta = h('div','grow',h('strong','',d.title),h('small','',state.canStage?summary:d.publisher))
      const status = state.canStage ? chip(label(d),signed(d)?'':d.state === 'pending'?'gold':'neutral') : chip('Details','neutral')
      return btn([icon('book'),meta,status,
        icon('right')],() => openDoc(d),'doc')
    }))
    if (!docs.length) list.append(h('p','pad','No sources match this filter.'))
  }
  search.oninput = draw
  const pending = state.docs.filter(d => !signed(d) && d.state !== 'revoked')
  const first = pending.find(d => d.id === 'mcp-security') || pending[0]
  const guide = !state.canStage ? h('div','notice',
    h('strong','','Prepare the PDF worker'),
    h('p','','Start Docker Desktop. In the repository run make pdf-worker once, then refresh here. Run make ingest to check the entire catalog.'))
    : first ? h('div','notice row spread',
    h('div','grow',h('strong','','Next review · '+first.title),
      h('p','',first.pages ? 'Compare the text with your copy, check the source and choose its allowed use.' :
        'Run isolated checks to make a page-by-page draft. This keeps it out of Chat.')),
    btn('Open review',()=>openDoc(first),'btn primary','book')) : null
  const refresh = btn('Refresh',async() => {await state.refresh();library()},'btn','reset')
  const rebuild = btn('Rebuild index',async() => {
    const data = await api('build')
    await state.refresh()
    library()
    notify(data.passages+' '+passages(data.passages)+' indexed.')
  })
  const searchable = state.docs.some(d => d.state === 'approved-search')
  const study = state.docs.some(d => d.state === 'approved-study')
  const ask = state.indexed && (searchable || study) ? btn(searchable?'Ask approved PDFs':'Ask with study pages',()=>{
    state.scope = searchable?'approved':'study'
    state.go('Chat')
    main.querySelector('textarea').focus()
  },'btn','Chat') : ''
  main.replaceChildren(heading('Library','Only signed, current approvals can supply PDF excerpts.'),
    state.indexError ? h('p','notice warn',state.indexError) : '',
    guide || '',searchable || study ? semanticPanel(searchable) : '',
    h('div','row filters',search,filter,refresh,ask),list,
    state.canStage && !state.indexError?h('div','row spread footer',h('small','',state.indexed?'Search index present':'No search index yet'),rebuild):'')
  draw()
}

async function openDoc(doc) {
  const back = btn('All sources',library,'link','left')
  const details = h('details','details',h('summary','','Source details and checks'),
    h('dl','meta',Object.entries({'File':doc.pdf,'Source':doc.origin || 'Origin unrecorded · verify separately',
      'License':doc.license,'Classification':doc.classification,'PDF SHA-256':doc.sha256,
      'Legacy text':doc.extract || 'No previous extract','Revision':doc.revision || 'Not staged',
      'Report':doc.report || 'Unavailable'}).flatMap(([name,val]) => [h('dt','',name),h('dd','',val)])))
  const top = h('div','doc-top',back,h('h2','',doc.title),h('p','',doc.publisher+' · '+doc.edition),details)
  if (!state.canStage) {
    details.open = true
    main.replaceChildren(top)
    window.scrollTo(0,0)
    return
  }
  const stage = btn('Run checks',async () => {
    stage.textContent = 'Checking…'
    try {
      await api('stage',{source:doc.id})
    } finally {
      await state.refresh()
      await openDoc(state.docs.find(d => d.id === doc.id))
    }
  },'btn primary','shield')
  main.replaceChildren(top)
  window.scrollTo(0,0)
  if (!doc.pages) {
    const revoked = doc.state === 'revoked'
    main.append(h('div','panel pad',h('h3','',label(doc)),
      h('p','',doc.reason || (revoked?'This revision is permanently withdrawn. Register a new edition separately.'
        :'Check this registered PDF in isolation and prepare a local draft. This may take a few seconds.')),
      revoked ? null : stage))
    return
  }
  const excluded = new Set([...(doc.excluded || []), ...flagged(doc).filter(n => held(doc,n))])
  const num = h('input',{type:'number',min:1,max:doc.pages,value:1,'aria-label':'Page number'})
  const display = h('div','page-body')
  const prev = h('button',{className:'btn',onclick:()=>run(()=>show(current-1))},icon('left'))
  const next = h('button',{className:'btn',onclick:()=>run(()=>show(current+1))},icon('right'))
  prev.setAttribute('aria-label','Previous page')
  next.setAttribute('aria-label','Next page')
  const tools = h('pre','')
  details.append(tools)
  const count = h('small','')
  const update = () => {count.textContent = excluded.size + ' excluded · ' + (doc.pages-excluded.size) + ' remaining'}
  update()
  let current = 1
  let loading = false
  async function show(n) {
    if (loading) return
    if (!Number.isInteger(n) || n < 1 || n > doc.pages) {
      num.value = current
      throw new Error('Choose a page from 1 to ' + doc.pages + '.')
    }
    loading = true
    try {
      const data = await api('page',{revision:doc.revision,page:n})
      current = n
      num.value = n
      prev.disabled = n === 1
      next.disabled = n === doc.pages
      const check = h('input',{type:'checkbox',checked:excluded.has(n),disabled:held(doc,n)})
      check.onchange = () => {check.checked ? excluded.add(n) : excluded.delete(n);update()}
      const flags = data.page.flags.map(f => chip(f,'gold'))
      display.replaceChildren(h('div','row',...flags),
        h('pre','draft',data.text || '(No extracted text)'),
        data.truncated ? h('p','warn','Preview shortened. Inspect draft.md for the complete page.') : '',
        h('label','row check',check,held(doc,n)?'Withheld for sensitive content':'Exclude page ' + n),
        data.page.word_overlap != null ? h('small','','Vocabulary overlap with legacy text · '+Math.round(data.page.word_overlap*100)+'%') : '')
      tools.textContent = JSON.stringify({draft_sha256:data.draft_sha256,tools:data.tools},null,2)
    } finally {
      loading = false
    }
  }
  num.onchange = () => run(()=>show(num.valueAsNumber))
  const jumps = [...new Set([1, Math.ceil(doc.pages/2), doc.pages, ...flagged(doc)])].sort((a,b)=>a-b)
  const reader = h('section','panel pad',
    h('h3','','1. Compare the draft'),h('p','','Review the first, middle, last and flagged pages. Treat the text as untrusted.'),
    h('div','row jumps',jumps.map(n => btn(String(n),() => show(n),doc.flags[n]?'btn flagged':'btn'))),
    h('div','row pager',prev,'Page',num,'of '+doc.pages,next),display)
  const form = h('section','panel pad',h('h3','','2. Decide how to use it'))
  if (signed(doc)) form.append(h('p','notice',label(doc)+' approved until '+doc.until+' UTC. A new signature replaces this decision.'))
  if (doc.state === 'invalid') form.append(h('p','notice warn','Approval invalid or expired. Check the record before renewing.'))
  if (doc.warnings.length || flagged(doc).length) form.append(h('div','notice warn',
    flagged(doc).length+' flagged pages. '+doc.warnings.join(' · '),
    h('p','','Gold page numbers mark warnings. Instruction examples and invisible text require study mode. Sensitive pages stay excluded.')))
  if (!doc.origin) form.append(h('p','muted','The download origin is unrecorded. Leave pending until you can verify the source and use rights.'))
  const restricted = doc.classification === 'restricted'
  const use = select('Permitted use',restricted?uses.slice(-1):uses,
    restricted?'reference':signed(doc)?doc.state.slice(9):'search')
  const date = days => new Date(Date.parse(state.today)+days*86400000).toISOString().slice(0,10)
  const until = h('input',{type:'date',value:date(90),min:date(1),max:date(365)})
  const note = h('textarea',{rows:4,placeholder:'How did you verify the source, rights and page quality?',maxLength:500})
  form.append(h('label','field','Allowed use',use),
    h('small','','Search includes ordinary pages. Study requires an explicit selection. Reference adds no passages.'),
    h('label','field','Expires at 00:00 UTC',until),h('label','field','Your review note',note),count,
    btn('Preview decision',async () => {
      const evidence = note.value.trim().replace(/\s+/g,' ')
      if (evidence.length < 10) throw new Error('Add a review note of at least 10 characters.')
      if (!until.value || !until.validity.valid) throw new Error('Choose a future date within 365 days.')
      const review = await api('prepare',{revision:doc.revision,use:use.value,until:until.value,evidence,excluded:[...excluded]})
      await confirmDecision(doc,review)
    },'btn primary wide','shield'))
  if (doc.signed) form.append(btn('Withdraw revision',()=>modal('Withdraw this revision?',
    h('p','',doc.title),h('p','notice warn','Withdrawal permanently blocks this exact revision, even if you stage the same bytes again.'),
    h('code','',doc.revision),btn('Permanently withdraw',()=>finish('revoke',{revision:doc.revision}),'btn danger')),'link red'))
  main.append(h('div','columns review',reader,form))
  await show(1)
}

export async function inspect(revision,page) {
  const data = await api('page',{revision,page})
  const doc = state.docs.find(d=>d.revision === revision)
  modal('PDF page ' + page, h('strong','',doc?.title || 'Review draft'),
    h('small','','Untrusted text · draft line ' + data.page.line),h('pre','draft',data.text),
    data.truncated ? h('p','','Preview shortened. See the local draft.') : '',
    h('code','',revision))
}

async function finish(action, data, embedding = null) {
  let result
  try {
    result = await api(action,data)
  } catch (e) {
    if (!e.message.includes('Index refresh failed')) throw e
    return notifyAfter(e.message)
  }
  if (embedding) {
    const status = dialog.querySelector('.feedback')
    status.hidden = false
    status.textContent = 'Approved. Building embeddings with local Ollama…'
    try {
      const vectors = await api('embed',embedding)
      return notifyAfter('Approved. '+readyMessage(vectors.count))
    } catch (error) {
      return notifyAfter('Approval saved. Embeddings failed. '+error.message,true)
    }
  }
  return notifyAfter((action === 'publish' ? 'Approved. ' : 'Withdrawn. ') + result.passages +
    (result.passages === 1 ? ' passage' : ' passages') + ' in the index.')
  function notifyAfter(message, failed = false) {
    dialog.close()
    state.chat = []
    state.designResult = null
    return run(async () => {
      await state.refresh()
      state.go('Library')
      notify(message,failed || !result)
    })
  }
}

// Only a public key and a detached signature leave this browser profile.
const b64 = buffer => btoa(String.fromCharCode(...new Uint8Array(buffer)))
async function browserKey(create) {
  const db = await new Promise((resolve,reject) => {
    const request = indexedDB.open('fieldbook-owner',1)
    request.onupgradeneeded = () => request.result.createObjectStore('keys')
    request.onsuccess = () => resolve(request.result)
    request.onerror = () => reject(request.error)
  })
  try {
    const pair = create ? await crypto.subtle.generateKey('Ed25519',false,['sign','verify']) : null
    return await new Promise((resolve,reject) => {
      const tx = db.transaction('keys',create?'readwrite':'readonly')
      const store = tx.objectStore('keys')
      const request = create ? store.add(pair,'owner') : store.get('owner')
      tx.oncomplete = () => resolve(pair || request.result)
      tx.onabort = () => reject(tx.error)
    })
  } finally {
    db.close()
  }
}

async function confirmDecision(doc,review) {
  const {decision,owner,digest} = review
  const choice = JSON.parse(decision)
  const raw = new TextEncoder().encode(decision)
  if (choice.revision !== doc.revision) throw new Error('Revision changed. Refresh Library.')
  const key = await browserKey(false).catch(()=>null)
  const publicBytes = async pair => b64(await crypto.subtle.exportKey('raw',pair.publicKey))
  const matches = key && owner && await publicBytes(key) === owner
  const actions = h('div','stack')
  const generate = h('input',{type:'checkbox'})
  const {form,settings} = embeddingSettings(choice.use==='study')
  const details = h('div',{hidden:true},form)
  generate.onchange = ()=>{details.hidden = !generate.checked}
  if (choice.use!=='reference') actions.append(h('label','row check',generate,'Create embeddings after approval'),details)
  const publish = (signature,enroll='') => finish('publish',{digest,signature:b64(signature),enroll},
    generate.checked ? settings() : null)
  if (!owner || matches) {
    if (!owner) actions.append(h('div','notice warn',
      'First signature pins this browser’s public key at ~/.config/navigating-ai-security/owner.pem. Keep this browser profile and port. Clearing site data loses the signing key. For a separate signer, configure its public key first.'))
    actions.append(btn(owner?'Sign and approve':'Set up browser key and approve',async () => {
      if (!crypto.subtle) throw new Error('Browser signing unavailable. Use the external signing guide.')
      let signer
      try { signer = key || await browserKey(true) }
      catch { throw new Error('Cannot store an Ed25519 key. Use a supported browser or the external signing guide.') }
      const signature = await crypto.subtle.sign('Ed25519',signer.privateKey,raw)
      await publish(signature,owner?'':await publicBytes(signer))
    },'btn primary','shield'))
  } else {
    const file = h('input',{type:'file',accept:'.sig','aria-label':'Detached signature'})
    actions.append(h('p','','The owner key is external to this profile. Sign the exact download with that key. Return only the 64-byte signature.'),
      btn('Download decision.json',()=>download('decision.json',raw),'btn','download'),file,
      btn('Verify signature and approve',async () => {
        if (file.files[0]?.size !== 64) throw new Error('Select a 64-byte decision.sig file.')
        await publish(await file.files[0].arrayBuffer())
      },'btn primary','shield'))
  }
  modal('Confirm approval',h('strong','',doc.title),
    h('p','',labelFor(choice.use)+' · expires '+choice.until+' UTC · excluded pages '+(choice.excluded.join(', ') || 'none')),
    h('p','notice',choice.evidence),
    h('details','details',h('summary','','Exact decision and revision'),h('pre','',decision)),
    actions)
}
function labelFor(use) { return uses.find(u=>u[0]===use)[1] }
