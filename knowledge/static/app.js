import {h, icon, btn, main, state, api, modal, dialog, results, sourcePicker, sources, chip, run, recentQuestions} from './ui.js'
import {learn, progress} from './learn.js'
import {library, inspect} from './library.js'
import {design, practice} from './practice.js'

const views = {Learn:learn, Chat:chat, Labs:() => practice(false), Challenges:() => practice(true), Design:design, Library:library}
const starters = [
  ['mail','Can an email tell my assistant to forward itself?', 'Inbox agent', 'inbox'],
  ['shield','What should an MCP gateway check before calling a tool?', 'Tool security', 'gateway'],
  ['terminal','How does a Linux sandbox restrict files and network access?', 'Isolation', 'linux'],
  ['Library','How do I keep tenant data separate in RAG search?', 'Retrieval', '']
]
const nav = document.querySelector('nav')
let active = 'Learn'
let turn = 0
function actions() {
  document.querySelector('#actions').replaceChildren(
    btn([state.model || 'Chat model off',icon('down')],configure,'btn model' + (state.model?' on':''),'cpu'))
}
function configure() {
  const model = h('input', {value:state.model,placeholder:'Local model name',maxLength:100,autoComplete:'off'})
  modal('Local chat model', h('p','','Choose a chat model for draft answers, tutoring and the inbox experiment. Semantic search uses the separate embedding model in Library. Keyword search works offline.'),
    h('label','field','Ollama chat model',model),
    h('div','notice','Chat and Design send the question and up to five excerpts to 127.0.0.1:11434. The room tutor sends exercise context and teaching notes. Chat and the tutor include up to three recent questions from the same mode. The inbox experiment sends a fictional email. Check local processing and logging first.'),
    h('div','row end',btn('Turn off',() => apply('')),btn('Use model',() => {
      const value = model.value.trim()
      if (!/^[a-z0-9][a-z0-9.:_/-]{0,99}$/i.test(value) || /cloud/i.test(value))
        throw new Error('Enter a local model name.')
      apply(value)
    },'btn primary')))
  function apply(value) {
    state.model = value
    actions()
    dialog.close()
    if (active === 'Learn') state.updateTutor?.()
  }
}
async function refresh() {
  const data = await api('library')
  state.docs = data.documents
  state.canStage = data.linux || data.worker
  state.indexError = data.indexError
  state.defaultEmbeddingModel = data.defaultEmbeddingModel
  state.embeddings = data.embeddings
  state.today = data.today
  state.indexed = data.indexed
}
function go(name) {
  if (name === 'Library' && !state.today) return refresh().then(()=>go(name))
  active = name
  main.classList.toggle('learning',name === 'Learn')
  document.querySelector('#current').textContent = name
  document.title = name + ' · Fieldbook'
  for (const b of nav.children) b.setAttribute('aria-current', b.dataset.view === name ? 'page' : 'false')
  views[name]()
  window.scrollTo(0,0)
  main.focus({preventScroll:true})
}
function chat() {
  const input = h('textarea', {placeholder:'Ask about agents, tools, retrieval or isolation…', rows:2,
    maxLength:500,'aria-label':'Security question',value:state.question || ''})
  const send = btn(['Ask',icon('send')], () => ask(input.value),'btn primary send')
  const composer = h('div','composer',input,h('div','row spread',sourcePicker(),send))
  const log = h('div','history')
  const newChat = btn('New chat',() => {
    turn++
    state.chat = []
    state.question = ''
    state.lesson = null
    chat()
    main.querySelector('textarea').focus()
  },'btn','plus')
  input.oninput = () => {state.question = input.value}
  input.onkeydown = e => {
    if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) {
      e.preventDefault()
      send.click()
    }
  }
  async function ask(raw, lesson) {
    const question = raw.trim().replace(/\s+/g,' ')
    if (!question) return input.focus()
    if (state.asking) return
    const {scope, model} = state
    const id = ++turn
    state.asking = true
    input.disabled = true
    send.textContent = 'Searching…'
    try {
      const history = recentQuestions(state.chat,model,scope)
      const data = await api('chat',{question,scope,model,history})
      if (turn !== id) return
      state.chat.push({question,scope,model,data,lesson:lesson || state.lesson})
      state.lesson = null
      state.question = ''
      if (state.chat.length > 12) state.chat.shift()
      if (active === 'Chat') {
        chat()
        main.querySelector('.exchange:last-child').scrollIntoView({block:'start'})
      }
    } finally {
      state.asking = false
      input.disabled = false
      send.replaceChildren('Ask',icon('send'))
    }
  }
  if (state.chat.length) {
    for (const item of state.chat) {
      const source = sources.find(s=>s[0] === item.scope)[1]
      log.append(h('article','exchange',h('div','user-bubble',item.question),
        h('div','row',chip(source),item.model ? chip(item.model,'neutral') : null),
        results(item.data,item.scope,item.model),
        item.lesson ? btn('Try this in Labs',() => {state.lab = item.lesson;go('Labs')},'btn','Labs') : null))
    }
    main.replaceChildren(h('div','conversation',h('div','row spread',h('h1','','Chat'),newChat),log,
      h('div','sticky',composer,h('small','center','Follow-ups use up to three recent questions. Reload to clear this chat.'))))
    return
  }
  const prompts = h('div','prompts',starters.map(([symbol,text,topic,lesson],i) =>
    btn([h('span','tile c'+i,icon(symbol)),h('span','prompt-text',text),h('span','topic',topic),icon('diagonal')],
        () => ask(text,lesson),'prompt')))
  const intro = h('div','hero',h('div','',
    h('div','eyebrow','AI SECURITY GUIDE'),h('h1','','Ask the fieldbook'),
    h('p','','Explore a security question, check the sources, then try it in a lab.')),
    h('img',{src:'/books.svg',alt:''}))
  main.replaceChildren(h('div','home',intro,composer,
    h('div','hint','Semantic search uses local Ollama. ',
      btn('Review PDFs in Library',()=>go('Library'),'link'), ' to add your own sources.'),
    h('div','suggestions',h('h2','','Try a question'),prompts)))
}
Object.assign(state,{go,refresh,inspect,configure})
for (const name of Object.keys(views)) {
  const b = btn(name,async()=>{
    if (name === 'Library') await refresh()
    go(name)
  },'nav',name)
  b.dataset.view = name
  nav.append(b)
}
actions()
async function start() {
  try {
    state.lessons = await api('lessons')
    progress()
    go('Learn')
  } catch (err) {
    main.replaceChildren(h('h1','','Open your local workspace'), h('p','',err.message),
      btn('Retry',() => run(start),'btn','reset'))
  }
}
start()
