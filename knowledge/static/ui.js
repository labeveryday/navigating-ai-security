// Data, including model output and document titles, always enters the DOM as text.
export function h(tag, attrs, ...children) {
  const el = document.createElement(tag)
  if (typeof attrs === 'string') el.className = attrs
  else for (const [key, value] of Object.entries(attrs || {})) {
    if (key.startsWith('aria-') || key === 'role') el.setAttribute(key, value)
    else el[key] = value
  }
  el.append(...children.flat().filter(c => c != null))
  return el
}

const paths = {
  Workbook: 'M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14',
  Practice: 'M9 3h6M10 3v7L4 19q-1 2 2 2h12q3 0 2-2l-6-9V3M7 15h10',
  trash: 'M4 6h16M9 6V3h6v3M6 6l1 15h10l1-15m-8 4v7m4-7v7',
  copy: 'M9 9h12v12H9zM15 6V3H3v12h3',
  clock: 'M3 12a9 9 0 1 0 3-6L3 9m0-5v5h5m4-2v5l4 2',
  search: 'M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0Zm-2 5 6 6',
  Learn: 'M2 9l10-5 10 5-10 5zM6 11v6q6 5 12 0v-6M22 9v7',
  Chat: 'M21 11.5a9 9 0 0 1-9 9 9 9 0 0 1-4-.9L3 21l1.4-5a9 9 0 1 1 16.6-4.5ZM8 10h8M8 14h5',
  Library: 'M3 4h4v16H3zM10 4h4v16h-4zM16 5l3-1 3 15-3 1z',
  Design: 'M9 3h6v5H9zM3 16h6v5H3zM15 16h6v5h-6zM12 8v4M6 16v-4h12v4',
  Labs: 'M9 3h6M10 3v7L4 19q-1 2 2 2h12q3 0 2-2l-6-9V3M7 15h10',
  Challenges: 'M5 22V3m0 1q4-3 8 0t7 0v11q-3 3-7 0t-8 0',
  cpu: 'M5 5h14v14H5zM9 9h6v6H9zM9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3m14-6h3m-3 6h3',
  book: 'M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14',
  right: 'M4 12h16m-6-6 6 6-6 6', left: 'M20 12H4m6-6-6 6 6 6',
  send: 'M12 20V4m-7 7 7-7 7 7', close: 'M6 6l12 12M6 18 18 6',
  diagonal: 'M5 19 18 6M7 6h11v11', check: 'M4 12l5 5L20 6',
  mail: 'M3 5h18v14H3zM3 6l9 7 9-7', plus: 'M5 12h14M12 5v14',
  shield: 'M12 2q4 3 9 4v5q0 7-9 11-9-4-9-11V6q5-1 9-4ZM8 12l3 3 5-6',
  terminal: 'M3 4h18v16H3zM6 9l3 3-3 3m6 0h5',
  down: 'M6 9l6 6 6-6', download: 'M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4',
  reset: 'M3 10a9 9 0 1 1 2 8M3 4v6h6',
}

export function icon(name) {
  const ns = 'http://www.w3.org/2000/svg'
  const svg = document.createElementNS(ns, 'svg')
  const path = document.createElementNS(ns, 'path')
  svg.setAttribute('viewBox', '0 0 24 24')
  svg.setAttribute('aria-hidden', 'true')
  path.setAttribute('d', paths[name])
  svg.append(path)
  return svg
}

export const main = document.querySelector('main')
export const dialog = document.querySelector('dialog')
export const state = {docs: [], lessons: [], scope: 'notes', model: '', solved: new Set()}
let timer
export function notify(text, error = false) {
  const el = dialog.open ? dialog.querySelector('.feedback') : document.querySelector('#status')
  el.textContent = text
  el.classList.toggle('error', error)
  el.hidden = false
  clearTimeout(timer)
  timer = setTimeout(() => { el.hidden = true }, error ? 9000 : 4500)
}
export async function run(fn, el) {
  if (el) el.disabled = true
  try {
    await fn()
  } catch (err) {
    notify(err.message, true)
  } finally {
    if (el) el.disabled = false
  }
}
export function btn(label, fn, cls = 'btn', symbol = '') {
  const button = h('button', {className:cls, type:'button'}, symbol ? icon(symbol) : null, label)
  button.onclick = () => run(fn, button)
  return button
}
export function modal(title, ...content) {
  const close = btn(icon('close'), () => dialog.close(), 'plain')
  close.setAttribute('aria-label','Close')
  dialog.replaceChildren(h('div','row spread',h('h2',{id:'dialog-title'},title),close),
    ...content, h('div',{className:'feedback notice',hidden:true,role:'alert'}))
  if (!dialog.open) dialog.showModal()
}
export function select(label, choices, current, change) {
  const el = h('select', {'aria-label':label}, choices.map(([value, name]) => h('option',{value},name)))
  el.value = current
  if (change) el.onchange = () => change(el.value)
  return el
}
export const chip = (text, kind = '') => h('span', 'chip ' + kind, text)
export function citation(source) {
  return h('details','reading',h('summary','case-citation',icon('book'),h('span','',h('strong','',source.section),
    h('small','',source.pdf+' · PDF page '+source.page)),icon('down')),
    h('p','','Inside the project folder, find this file in ',h('code','','docs/sources/'),
      '. Use the page number in your PDF viewer, counting the cover as page 1. The corresponding notebook includes a link to this page.'))
}
export const heading = (title, sub) => h('div','heading',h('h1','',title),h('p','',sub))
export function download(filename, text, type='text/plain;charset=utf-8') {
  const url = URL.createObjectURL(new Blob([text], {type}))
  h('a', {href:url, download:filename}).click()
  setTimeout(() => URL.revokeObjectURL(url), 5000)
}
export function notebookButton(filename, label='Download a copy') {
  return btn(label, async () => {
    const {text} = await api('notebook', {filename})
    download(filename, text, 'application/x-ipynb+json')
  }, 'link', 'download')
}

export function notebookGuide(filename) {
  modal('Run '+filename,
    h('p','','Your project already contains this notebook. Keep Fieldbook running and open a second Terminal window.'),
    h('p','','Type ',h('code','','cd'),' followed by a space. Drag the navigating-ai-security folder from Finder into Terminal and press Return. Then run'),
    h('pre','snippet','make notebooks'),
    h('p','',filename==='00-start.ipynb'?'JupyterLab opens Lesson 00.':
      'JupyterLab opens Lesson 00. In the file browser on the left, open the labs folder and double-click '+filename+'.'),
    h('p','','Choose Python 3 if asked for a kernel. Click the first code cell and press Shift + Return. The result appears underneath.'),
    h('small','','If JupyterLab is missing, run make setup in the project folder first. The download includes any saved edits and outputs.'),
    notebookButton(filename))
}

export function notebookHelp(filename) {
  return btn('Run '+filename,()=>notebookGuide(filename),'link','terminal')
}

const key = new URLSearchParams(location.hash.slice(1)).get('session')
if (key) {
  history.replaceState(null, '', '/')
  sessionStorage.setItem('fieldbook-session', key)
}
const session = sessionStorage.getItem('fieldbook-session')
export async function api(action, data = {}, onText = null) {
  if (!session) throw new Error('Run make app, then open the private link printed in your terminal.')
  let response
  try {
    response = await fetch('/api/' + action, {
      method:'POST', redirect:'error', credentials:'omit',
      headers:{'Content-Type':'application/json','X-Session':session,
        Accept:onText?'application/x-ndjson':'application/json'},
      body:JSON.stringify(data)
    })
  } catch {
    throw new Error('Workspace disconnected. Check the terminal and open the current private link.')
  }
  if (response.ok && onText) {
    const stream = response.body.pipeThrough(new TextDecoderStream())
    const reader = stream.getReader()
    let buffer = ''
    for (;;) {
      const {value,done} = await reader.read()
      if (done) throw new Error('Reply interrupted. Check Ollama and try again.')
      const lines = (buffer+value).split('\n')
      buffer = lines.pop()
      for (const line of lines) {
        const event = JSON.parse(line)
        if (event.error) throw new Error(event.error)
        if (event.result) return event.result
        onText(event.text)
      }
    }
  }
  const result = await response.json()
  if (!response.ok) throw new Error(result.error)
  return result
}

export const sources = [['notes','Teaching notes'],['approved','Approved PDFs'],['study','PDFs + study pages'],
  ['semantic','Semantic PDFs · Ollama'],['semantic-study','Semantic + study · Ollama']]
// The optional room tutor has its own short-lived question history.
export function recentQuestions(log, model, scope) {
  const recent = []
  for (const turn of log.slice(-3).reverse()) {
    if (turn.model !== model || turn.scope !== scope) break
    recent.unshift(turn.question)
  }
  return recent
}
export function sourcePicker() {
  return h('label','picker',icon('book'),select('Answer sources',sources,state.scope,v => {state.scope = v}),icon('down'))
}
export function results({hits, draft, guide}, scope, model) {
  const notes = scope === 'notes'
  const content = h('div','response')
  if (!hits.length) {
    content.append(h('p','',notes ? 'No matching teaching note. Try “inbox”, “MCP”, “RAG” or “Linux”.'
      : 'No matching approved passage. Check the Library for pending reviews or try other keywords.'))
    if (!notes) content.append(btn('Open library', () => state.go('Library'),'btn','Library'))
    return content
  }
  if (draft) content.append(h('div','notice',h('strong','','Local draft · verify against the excerpts'),h('p','preserve',draft)))
  else if (model) content.append(h('p','notice warn','No usable local model answer. Showing retrieved evidence only.'))
  if (guide) content.append(h('div','notice',guide))
  hits.forEach((hit,i) => {
    const pointer = notes ? hit.source + ' · line ' + hit.page : hit.edition + ' · PDF page ' + hit.page
    const title = h('div','row',chip('['+(i+1)+']'),h('strong','',hit.title),hit.study ? chip('Study','gold') : null,
      hit.similarity != null ? chip('Cosine '+hit.similarity.toFixed(3),'neutral') : null)
    const body = h('div','excerpt',title,h('p','',hit.text),h('small','',pointer))
    if (!notes) body.append(btn('Inspect page ' + hit.page, () => state.inspect(hit.revision,hit.page),'link','book'))
    content.append(body)
  })
  return content
}
