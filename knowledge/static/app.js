import {h, icon, btn, main, state, api, modal, dialog, run} from './ui.js'
import {learn, progress} from './learn.js'
import {library, inspect} from './library.js'
import {design, practice} from './practice.js'
import {chat, newChat, loadThreads, clearPDFChat, switchModel} from './chat.js'
import {workbook} from './workbook.js'
import {learningPath, capstone} from './path.js'

const views = {Chat:chat, Path:learningPath, Capstone:capstone, Workbook:workbook, Learn:learn, Labs:()=>practice(false),
  Challenges:()=>practice(true), Design:design, Library:library}
const sections = ['Chat','Path','Workbook','Practice','Design','Library']
const nav = document.querySelector('nav')
function actions() {
  const model = btn([h('span','',state.model || 'Choose model'),icon('down')],
    ()=>configure(),'btn model' + (state.model?' on':''),'cpu')
  document.querySelector('#actions').replaceChildren(model)
}
function configure(resume) {
  const input = h('input',{value:state.model,placeholder:'Or enter an installed model tag',maxLength:165,autoComplete:'off'})
  const list = h('div','model-list',h('small','','Looking for installed models…'))
  const submit = btn(resume?'Use model and send':'Use model',()=>apply(input.value.trim()),'btn primary')
  input.onkeydown = e=>{if (e.key==='Enter') submit.click()}
  modal('Choose a local Ollama model',
    h('p','','Choose a chat model installed on this computer. Embedding models are for PDF search only.'),
    list,h('label','field','Model name',input),
    h('small','','Chat sends recent turns, your message and matching passages to 127.0.0.1:11434. Replies are saved in this checkout. Switching models starts a new chat.'),
    h('div','row spread',state.model?btn('Disconnect',()=>apply(''),'link'):null,submit))
  async function discover() {
    list.replaceChildren(h('small','','Looking for installed models…'))
    try {
      const choices = await api('models')
      if (!choices.length) throw new Error('No local models found. Check ollama list on this computer.')
      list.replaceChildren(...choices.map(tag=>btn([h('span','grow',tag),icon(tag===state.model?'check':'right')],
        ()=>apply(tag),'model-option','cpu')))
    } catch (err) {
      list.replaceChildren(h('p','',err.message),btn('Refresh models',discover,'link','reset'))
    }
  }
  function apply(value) {
    if (value && (!/^[a-z0-9][a-z0-9._/-]{0,99}(:[a-z0-9._-]{1,64})?$/i.test(value) || /cloud|\.{2}|\/\//i.test(value)))
      throw new Error('Enter an installed local model name.')
    if (!value && !state.model) throw new Error('Choose a model first.')
    if (value && !value.includes(':')) value += ':latest'
    dialog.close()
    switchModel(value)
    if (value && resume) resume()
  }
  discover()
}
async function refresh() {
  const data = await api('library')
  Object.assign(state,{docs:data.documents,canStage:data.linux || data.worker,indexError:data.indexError,
    defaultEmbeddingModel:data.defaultEmbeddingModel,embeddings:data.embeddings,today:data.today,indexed:data.indexed})
}
function go(name) {
  if (name === 'Library' && !state.today) return refresh().then(()=>go(name))
  state.view = name
  main.classList.toggle('learning',name === 'Learn')
  main.classList.toggle('chat',name === 'Chat')
  const section = ['Learn','Labs','Challenges'].includes(name)?'Practice':name==='Capstone'?'Path':name
  const title = name==='Capstone'?'Capstone':section==='Path'?'Learning path':section
  document.querySelector('#current').textContent = title
  document.title = title + ' · Fieldbook'
  for (const b of nav.children) b.setAttribute('aria-current',b.dataset.view === section?'page':'false')
  views[name]()
  if (section === 'Practice') {
    const tabs = [['Learn','Guided rules'],['Labs','Policy simulator'],['Challenges','Challenges']]
    main.prepend(h('div','row practice-menu',tabs.map(([key,label])=>
      btn(label,()=>go(key),'btn'+(key===name?' active':'')))))
  }
  window.scrollTo(0,0)
  main.focus({preventScroll:true})
  if (name==='Chat') state.focusChat()
}
Object.assign(state,{go,refresh,inspect,configure,actions,newChat,clearPDFChat})
for (const name of sections) {
  const label = name==='Path'?h('span','path-label',h('span','','Learning '),'path'):name
  const b = btn(label,async()=>{
    if (name === 'Library') await refresh()
    go(name==='Practice'?'Learn':name)
  },'nav',name==='Path'?'Learn':name)
  if (name==='Path') b.setAttribute('aria-label','Learning path')
  b.dataset.view = name
  nav.append(b)
}
async function start() {
  try {
    state.lessons = await api('lessons')
    state.course = await api('workbook')
    await loadThreads()
    progress()
    actions()
    go('Chat')
  } catch (err) {
    main.replaceChildren(h('h1','','Open your local workspace'), h('p','',err.message),
      btn('Retry',() => run(start),'btn','reset'))
  }
}
start()
