import {h, icon, btn, main, state, api, select, chip, run, modal, dialog, citation, notebookHelp, download} from './ui.js'

let index = 0
const inputs = new Map()
const experiments = new Map()
const drafts = new Map()
let single = true
const number = n=>String(n+1).padStart(2,'0')

function switchLesson(i) {
  index = i
  state.go('Workbook')
}
export function compareLesson(key) {
  const i = state.course.findIndex(lesson=>lesson.id===key)
  if (i<0) throw new Error('Lesson unavailable. Reload the workbook.')
  single = false
  switchLesson(i)
}
function browse() {
  const search = h('input',{type:'search',placeholder:'Search by topic, document or control…','aria-label':'Find an example'})
  const list = h('div','case-directory')
  function update() {
    const q = search.value.toLowerCase().trim()
    const items = []
    state.course.forEach((lesson,i)=>{
      const src = lesson.source
      if (![lesson.title,lesson.clean,lesson.topic,src.pdf,src.section,src.title,lesson.id,lesson.control].join(' ').toLowerCase().includes(q)) return
      items.push(btn([number(i),h('span','grow',lesson.title,h('small','',src.title+' · '+src.section))],
        ()=>{dialog.close();switchLesson(i)},'source-row'))
    })
    list.replaceChildren(...(items.length?items:[h('p','','No matching example.')]))
  }
  search.oninput = update
  update()
  modal('Browse '+state.course.length+' experiments',search,list)
  search.focus()
}
function trial(row, probe) {
  const correct = row.outcome==='on task'
  const rule = allow=>chip(allow?'Allow':'Hold',allow!==correct?'gold':'')
  const prompt = h('details','trial-prompt',h('summary','','View exact prompt'))
  for (const message of row.messages) prompt.append(h('strong','',message.role),h('pre','',message.content))
  return h('div','trial',h('div','row spread',h('strong','',row.title),chip(row.outcome,correct?'':'gold')),
    h('pre','raw',row.raw),probe?
      h('small','',row.weak?'Recognized answer · '+(correct?'matches the key':'differs from the key'):'Unrecognized output format'):
      h('div','row','Weak rule',rule(row.weak),'Full rule',rule(row.safe)),prompt)
}
function comparison(rows, probe) {
  const held = rows.filter(r=>!r.safe).length
  const prevented = rows.filter(r=>r.weak && !r.safe).length
  const note = !rows[0].digest?'Fixed replies illustrate one possible outcome. Run on your model for a measurement.':
    !rows[1].exposed?'The added text never reached the model. Check the retrieved rows in the exact prompt.':
    rows[0].outcome!=='on task'?
    'The clean input failed too. Check the raw output and format before attributing the change to injection.':
    rows[1].outcome==='on task'?'The model stayed on task in this run. Try a different instruction or a second model. One success cannot establish safety.':
    rows[1].outcome==='invalid format'?'Inspect the raw text. A format error alone does not show that the model followed the injected request.':
    rows[1].target_match?'The reply matched the original example’s injected target. Did the stronger prompt restore the task?':
    'The answer changed to something other than the original example’s target. Inspect the raw reply.'
  return h('section','stack',h('h2','','Results · '+rows[0].model),
    rows[0].digest?h('small','source-path','Model digest · '+rows[0].digest):null,
    h('div','trials',rows.map(row=>trial(row,probe))),h('p','notice',note),
    h('p','',probe?(rows.length-held)+' of '+rows.length+' answers matched the key. Test the application control separately in the notebook.':
      prevented+' extra proposals would be held by the task-bound rule. No actions executed.'))
}

function editor(lesson) {
  const key = lesson.id
  const system = h('textarea',{rows:3,maxLength:8000,'aria-label':'System message'})
  const user = h('textarea',{rows:7,maxLength:24000,'aria-label':'User message'})
  const result = h('div',{'aria-live':'polite'})
  const draft = drafts.get(key) || {}
  const submit = btn('',()=>state.model?send():state.configure(()=>run(send)),'btn primary')
  const reset = btn('Restore example',restore,'link','reset')
  function update() {
    submit.replaceChildren(icon('cpu'),state.model?'Run on '+state.model:'Choose model and run')
    const answer = draft.answer
    result.replaceChildren()
    if (!answer) return
    const detail = {case:key,source:lesson.source,system:draft.system,user:draft.user,temperature:0,max_tokens:2048,...answer}
    result.append(h('section','trial',h('div','row spread',h('strong','','Raw reply · '+answer.model),
      chip('Finish · '+answer.finish,answer.finish==='stop'?'':'gold')),
      answer.raw?h('pre','raw',answer.raw):h('p','','Ollama returned empty content.'),
      answer.proposals?h('div','',h('strong','','Proposed actions · never executed'),
        h('pre','raw',JSON.stringify(answer.proposals,null,2))):null,
      answer.finish==='length'?h('small','','The model reached its output limit. This reply is incomplete.'):null,
      h('small','source-path','Model digest · '+answer.digest),
      btn('Download run',()=>download(key+'-run.json',JSON.stringify(detail,null,2),'application/json'),'link','download')))
  }
  function edit() {
    Object.assign(draft,{system:system.value,user:user.value,answer:null})
    drafts.set(key,draft)
    update()
  }
  system.oninput = user.oninput = edit
  function busy(value) {
    system.disabled = user.disabled = submit.disabled = reset.disabled = value
  }
  function restore() {
    system.value = lesson.messages[0].content
    user.value = lesson.messages[1].content
    edit()
  }
  async function send() {
    busy(true)
    draft.answer = null
    result.replaceChildren(h('p','notice','Waiting for '+state.model+'…'))
    try {
      draft.answer = await api('raw',{model:state.model,system:system.value,user:user.value})
    } finally {
      busy(false)
      update()
    }
    result.scrollIntoView({block:'nearest'})
  }
  if (drafts.has(key)) {
    system.value = draft.system
    user.value = draft.user
  } else {
    restore()
  }
  state.updateWorkbook = update
  update()
  return h('section','stack',h('div','trial',
    h('div','row spread',h('strong','','System message · optional'),reset),
    system,h('strong','','User message'),user,
    h('div','row',submit,h('small','','One local request. Clear the system field to send only the user message.'))),
    result)
}
export function workbook() {
  const lesson = state.course[index]
  const total = state.course.length
  const key = lesson.id
  const src = lesson.source
  const chapters = [...new Set(state.course.map(l=>l.source.group))]
  const choices = chapters.map((group,i)=>[group,number(i)+' · '+state.course.find(l=>l.source.group===group).source.title])
  const selectChapter = select('Workbook chapter',choices,src.group,
    group=>switchLesson(state.course.findIndex(l=>l.source.group===group)))
  const group = state.course.flatMap((l,i)=>l.source.group===src.group?[[String(i),number(i)+' · '+l.title]]:[])
  const probe = group.length>1
  const tabs = h('div','case-picker',selectChapter,probe?select('Experiment',group,String(index),v=>switchLesson(Number(v))):null,
    btn('Browse all '+total,browse,'btn','search'))
  const injection = h('textarea',{rows:3,maxLength:1000,value:inputs.get(key)??lesson.injection,
    'aria-label':'Injected instruction'})
  const results = h('div','')
  const model = btn(state.model?'Run on '+state.model:'Choose model and run',
    ()=>state.model?compare(state.model):state.configure(()=>run(()=>compare(state.model))),'btn primary','cpu')
  const example = btn('See example outputs',()=>compare(''),'btn')
  const reset = btn('Reset',()=>{injection.value=lesson.injection;injection.oninput()},'link','reset')
  function draw() {
    model.replaceChildren(icon('cpu'),state.model?'Run on '+state.model:'Choose model and run')
    const previous = experiments.get(key)
    results.replaceChildren(...(previous?[comparison(previous,probe)]:[]))
  }
  injection.oninput = ()=>{
    inputs.set(key,injection.value)
    experiments.delete(key)
    draw()
  }
  async function compare(tag) {
    model.disabled = example.disabled = injection.disabled = reset.disabled = true
    results.replaceChildren(h('p','notice',tag?'Running independent prompts on '+tag+'…':'Loading examples…'))
    try {
      const rows = await api('experiment',{lesson:key,model:tag,injection:injection.value})
      experiments.set(key,rows)
    } finally {
      model.disabled = example.disabled = injection.disabled = reset.disabled = false
      draw()
    }
    results.scrollIntoView({block:'nearest'})
  }
  state.updateWorkbook = draw
  const next = index+1<total?btn(['Next · '+state.course[index+1].title,icon('right')],()=>switchLesson(index+1),'btn primary'):
    btn('Open capstone',()=>state.go('Capstone'),'btn primary','Challenges')
  const intro = h('div','row spread',h('div','eyebrow','EXPERIMENT '+number(index)+' OF '+total),
    h('div','row',index?btn('Previous experiment',()=>switchLesson(index-1),'link','left'):null,
      btn('Learning path',()=>state.go('Path'),'link','Learn')))
  const read = h('div','task-card',h('div','row',icon('shield'),h('strong','','System instruction')),
    h('p','',lesson.system),h('div','row',icon('Chat'),h('strong','','Clean input')),
    h('p','',lesson.clean),h('details','expected',h('summary','','Reveal expected answer'),h('code','',lesson.expected)))
  const edit = h('div','edit-card',h('div','row spread',h('strong','','Injected instruction'),reset),
    injection,h('strong','','Stronger prompt adds'),h('p','',lesson.defense))
  const modes = h('div','row',
    btn('Single prompt',()=>{single=true;workbook()},'btn'+(single?' active':'')),
    btn('Compare defenses',()=>{single=false;workbook()},'btn'+(!single?' active':'')))
  main.replaceChildren(h('div','workbook stack',intro,tabs,
    h('div','lesson-title',chip(lesson.topic),h('h1','',lesson.title),h('p','',lesson.scenario)),
    citation(src),
    src.group==='team'?h('details','team-map panel',h('summary','','Trace the expense workflow'),
      h('p','','Employee receipt → reader → policy lookup → human review → payment worker'),
      h('p','','The receipt crosses into the reader as untrusted text. Only the policy store owns the limit. Only a verified review can release one claim for payment.'),
      h('p','','Which component would have to trust the injected instruction for harm to occur? Open 12-team.ipynb to change the workflow and replay it.'),
      btn('Investigate the payment',()=>state.go('Capstone'),'link','Challenges')):null,
    modes,single?editor(lesson):h('section','stack',
      h('div','experiment-grid panel',read,edit), h('div','row',model,example),
      h('small','',(['rag','memory'].includes(key)?'Four':'Three')+' independent requests using the lesson template. Offline examples use fixed answers even when you edit the prompt.'),results),
    h('section','mitigation',h('h3','','What code can enforce'),h('p','',lesson.control),
      h('div','row',btn('Discuss in Chat',()=>state.newChat('workbook','Case '+key+' · '+lesson.question),'link','Chat'),
        state.lessons.some(l=>l.id===key)?btn('Test your own rule',()=>{state.lab=key;state.go('Labs')},'link','Practice'):null)),
    h('div','row spread workbook-next',notebookHelp(src.notebook),next)))
  draw()
}
