import {h, icon, btn, main, state, api, modal, dialog, sources, select, run, notify} from './ui.js'

const choices = [['guides','Security guides'],['workbook','Workbook cases'],...sources.slice(1),['none','Model only']]
const starters = [
  ['Chat','Prompt injection','What’s the difference between direct and indirect prompt injection? Give me an example of each.'],
  ['mail','EchoLeak','Walk me through EchoLeak. Where would you break the chain?'],
  ['Library','RAG security','How can I keep one tenant’s documents out of another tenant’s RAG results?'],
  ['shield','Agent permissions','What does least agency look like for an assistant with access to email?']
]
let threads = []
let current = {thread:'', turns:[], scope:'guides', draft:''}
let pending = null

function threadList() {
  return h('div','thread-list',threads.map(t=>{
    const open = btn(t.title,async()=>{
      const saved = await api('thread',{thread:t.id})
      current = {...saved,draft:''}
      state.model = saved.model
      dialog.close()
      state.actions()
      state.go('Chat')
    },'thread-title')
    open.title = t.title
    const remove = btn(icon('trash'),()=>modal('Delete this conversation?',
      h('p','',t.title),h('small','','This removes the saved questions, replies and references from this checkout.'),
      h('div','row end',btn('Cancel',()=>dialog.close()),btn('Delete chat',async()=>{
        await api('forget',{thread:t.id})
        dialog.close()
        if (current.thread === t.id) newChat()
        await loadThreads()
      },'btn danger'))),'plain')
    remove.setAttribute('aria-label','Delete chat '+t.title)
    return h('div','thread'+(t.id===current.thread?' selected':''),open,remove)
  }))
}
function sidebar() {
  document.querySelector('#recents').replaceChildren(
    btn('New chat',()=>newChat(),'new-chat','plus'),
    threads.length?h('div','saved-title','Saved chats'):'', threadList())
}
export async function loadThreads() {
  threads = await api('threads')
  sidebar()
}
export function newChat(scope=current.scope, draft='') {
  current = {thread:'',turns:[],scope,draft}
  state.go('Chat')
}
export function clearPDFChat() {
  if (!['guides','workbook','none'].includes(current.scope)) {
    current = {thread:'',turns:[],scope:'guides',draft:''}
    sidebar()
  }
}
export function switchModel(model) {
  if (model!==state.model && current.thread) {
    current = {thread:'',turns:[],scope:current.scope,draft:current.draft}
  }
  state.model = model
  state.actions()
  sidebar()
  if (state.view==='Chat') chat()
  if (state.view==='Learn') state.updateTutor?.()
  if (state.view==='Workbook') state.updateWorkbook?.()
}

function reference(hit, index) {
  const pointer = hit.case?'Authored exercise · reading in '+hit.source+' · PDF page '+hit.page:
    hit.revision ? hit.edition+' · PDF page '+hit.page :
    'docs/extracted/'+hit.source+' · lines '+hit.line+'–'+hit.end
  modal('Source ['+index+']', h('strong','',hit.title),h('small','source-path',pointer),
    hit.section?h('p','',hit.section):null,h('pre','source-text',hit.text),
    hit.revision?btn('Read PDF page '+hit.page,()=>state.inspect(hit.revision,hit.page),'btn','book'):null)
}
function copy(text) {
  const b = btn(icon('copy'),async()=>{
    await navigator.clipboard.writeText(text)
    notify('Copied')
  },'plain copy')
  b.title = 'Copy'
  b.setAttribute('aria-label','Copy')
  return b
}
// A small, inert Markdown subset. No HTML, images, URLs or arbitrary attributes from a model.
function formatted(text, hits) {
  const body = h('div','prose')
  const cited = new Set()
  function inline(line) {
    return line.split(/(`[^`\n]+`|\*\*[^*\n]+\*\*|\[\d{1,6}\])/g).map(part=>{
      if (part.startsWith('`') && part.endsWith('`')) return h('code','',part.slice(1,-1))
      if (part.startsWith('**') && part.endsWith('**')) return h('strong','',part.slice(2,-2))
      if (hits.length && /^\[\d+\]$/.test(part)) {
        const n = Number(part.slice(1,-1))
        const hit = hits[n-1]
        if (!hit) return h('span',{className:'unknown-cite',title:'No matching source'},part+'?')
        cited.add(n)
        const b = btn(part,()=>reference(hit,n),'cite')
        b.title = hit.title
        return b
      }
      return part
    })
  }
  const blocks = text.split('```')
  blocks.forEach((block,i)=>{
    if (i%2) {
      const code = block.replace(/^[\w.+#-]*\r?\n/,'').trimEnd()
      body.append(h('div','snippet',copy(code),h('pre','',code)))
      return
    }
    let list, paragraph
    for (const line of block.split('\n')) {
      const title = line.match(/^#{1,6}\s+(.+)/)
      const bullet = line.match(/^\s*(?:([-*+])|\d+[.)])\s+(.+)/)
      if (!bullet) list = null
      if (title || bullet || !line.trim()) paragraph = null
      if (title) body.append(h('h3','',inline(title[1])))
      else if (bullet) {
        const tag = bullet[1]?'ul':'ol'
        if (list?.localName!==tag) {
          list = h(tag,'')
          body.append(list)
        }
        list.append(h('li','',inline(bullet[2])))
      } else if (line.trim()) {
        if (!paragraph) {
          paragraph = h('p','')
          body.append(paragraph)
        } else paragraph.append('\n')
        paragraph.append(...inline(line))
      }
    }
  })
  return {body,cited}
}
function references(hits, cited) {
  if (!hits.length) return h('small','','No matching passages · answer from the model')
  const label = cited.size ? cited.size+' cited · '+hits.length+' retrieved' : 'Retrieved passages ('+hits.length+')'
  const panel = h('details','sources',h('summary','',icon('book'),label,icon('down')))
  hits.forEach((hit,i)=>{
    panel.append(btn([h('span','', '['+(i+1)+']'),h('span','grow',hit.title,
      h('small','',hit.section || 'PDF page '+hit.page)),cited.has(i+1)?h('small','','Cited'):null,icon('right')],
      ()=>reference(hit,i+1),'source-row'))
  })
  return panel
}
function exchange(turn, model, scope) {
  const article = h('article','turn',h('div','question',turn.question))
  if (!turn.answer) {
    article.append(h('p','notice warn','A source is unavailable. This reply and later context have been withheld.'))
    return article
  }
  const {body,cited} = formatted(turn.answer,turn.hits)
  article.append(h('div','model-name',icon('cpu'),model),body,
    h('div','turn-actions',copy(turn.answer),scope!=='none'?references(turn.hits,cited):null))
  return article
}

export function chat() {
  sidebar()
  const session = current
  const empty = !session.turns.length && !session.waiting && !session.incomplete
  const input = h('textarea',{placeholder:empty?'Ask anything about AI security…':'Ask a follow-up…',
    rows:2, maxLength:8000, 'aria-label':'Message',value:session.draft})
  const send = btn(icon('send'),()=>ask(),'btn primary send')
  send.setAttribute('aria-label','Send message')
  send.title = 'Send message'
  const source = select('Chat sources',choices,session.scope,scope=>newChat(scope,input.value))
  source.title = 'Changing sources starts a new chat'
  const search = btn('Search only',()=>ask(true),'plain search-only','search')
  const composer = h('div','composer',input,h('div','row spread',
    h('label','picker',icon('book'),source,icon('down')),h('div','row',session.scope!=='none'?search:null,send)))
  const footer = h('div','composer-note',empty?
    session.scope==='guides'?'Searches seven bundled guides. Answers are saved on this computer.':
    session.scope==='workbook'?'Uses workbook examples and PDF references. Chats are saved on this computer.':
    session.scope==='none'?'Only your conversation goes to Ollama. Chats are saved on this computer.':
    'Uses your reviewed Library. Chats are saved on this computer.':
    'Check the sources. Changing the model or source starts a new chat.')
  const mobile = h('div','mobile-chats',btn('New chat',()=>newChat(),'link','plus'),
    threads.length?btn('Saved chats',()=>modal('Saved chats',threadList()),'link','clock'):null)
  const log = h('div','transcript',session.turns.map(t=>exchange(t,session.model,session.scope)))
  if (session.incomplete) log.append(h('article','turn',
    h('div','question',session.incomplete.question),
    h('small','notice warn','Incomplete reply · unsaved and excluded from follow-ups'),
    h('pre','source-text',session.incomplete.partial),copy(session.incomplete.partial)))
  if (session.waiting) log.append(session.waiting)
  const prompts = h('div','chat-prompts',starters.map(([symbol,label,text])=>
    btn([icon(symbol),label],()=>{input.value = text;resize();input.focus()},'starter')))
  const intro = h('div','chat-intro',h('div','mark',icon('book')),h('h1','','What would you like to learn?'))
  const controls = session.stale?btn('Start a new chat',()=>newChat(),'btn primary','plus'):
    h('div','dock',composer,footer)
  const start = btn(['New to AI security? Start here',icon('right')],()=>state.go('Path'),'link start-path')
  main.replaceChildren(mobile,empty?h('div','welcome',intro,controls,prompts,start):h('div','dialogue',log,controls))
  function resize() {
    session.draft = input.value
    input.style.height = 'auto'
    input.style.height = Math.min(input.scrollHeight+2,220)+'px'
  }
  input.oninput = resize
  input.onkeydown = e=>{
    if (e.key==='Enter' && !e.shiftKey && !e.isComposing) {
      e.preventDefault()
      send.click()
    }
  }
  state.focusChat = ()=>{
    if (!empty) window.scrollTo(0,document.body.scrollHeight)
    if (window.innerWidth>700) input.focus({preventScroll:true})
  }
  if (session.draft) resize()

  async function ask(onlySearch=false) {
    const question = session.draft
    if (!question.trim()) return input.focus()
    if (pending) throw new Error('A reply is already in progress.')
    const scope = session.scope
    if (onlySearch) {
      const {hits} = await api('search',{scope,question})
      modal('Search results',h('small','','No chat model used. These passages are not saved as a reply.'),
        ...(hits.length?hits.map((hit,i)=>btn([h('span','grow',hit.title,h('small','',hit.text.slice(0,140)+'…')),
          icon('right')],()=>reference(hit,i+1),'source-row')):[h('p','','No results. Try another query or source.')]))
      return
    }
    if (!state.model) return state.configure(()=>run(()=>ask()))
    session.model = state.model
    session.incomplete = null
    pending = session
    const output = h('div','streaming','Waiting for '+session.model+'…')
    session.waiting = h('article','turn',h('div','question',question),output)
    session.draft = ''
    chat()
    state.focusChat()
    let partial = ''
    try {
      const result = await api('chat',{thread:session.thread,question,scope,model:session.model},text=>{
        const follow = window.scrollY+innerHeight > document.documentElement.scrollHeight-100
        partial += text
        output.textContent = partial
        if (output.isConnected && follow) window.scrollTo(0,document.body.scrollHeight)
      })
      session.thread = result.thread
      session.turns.push(result)
      threads = [{id:session.thread,title:session.turns[0].question.slice(0,80)},...threads.filter(t=>t.id!==session.thread)]
      sidebar()
    } catch (err) {
      if (partial) session.incomplete = {question,partial}
      session.draft ||= question
      throw err
    } finally {
      pending = session.waiting = null
      if (session===current && state.view==='Chat') {
        const follow = window.scrollY+innerHeight > document.documentElement.scrollHeight-100
        chat()
        if (follow) state.focusChat()
      }
    }
  }
}
