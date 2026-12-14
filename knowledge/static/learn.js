import {api, btn, h, icon, main, state, select, chip, recentQuestions, citation, notebookHelp} from './ui.js'
import {compareLesson} from './workbook.js'

const storageKey = 'fieldbook.rooms.v1'
const steps = ['Read the task','Predict the result','Build the rule','Earn the flag']
const saved = (() => {
  try { return JSON.parse(localStorage.getItem(storageKey)) || {} }
  catch { return {} }
})()
const records = new Map()
const conversations = new Map()
let current
let canSave = true

function options(lab, key) {
  const skip = ['skip','Leave out']
  if (key === lab.field) return [skip, ['first',JSON.stringify(lab.baseline[key])], ['selected','selected']]
  if (key === 'tenant') return [skip,['blue','"blue"'],['red','"red"']]
  return [skip,['correct',JSON.stringify(lab.baseline[key])],['different',JSON.stringify(lab.cases[1].proposal[key])]]
}

function record(lab) {
  if (!records.has(lab.id)) {
    const old = saved.rooms?.[lab.id]
    const rule = initialRule(lab,old?.rule)
    const done = old?.flag === 'FLAG{'+lab.id+'_room_complete}'
    const step = Number.isInteger(old?.step) && old.step >= 0 && old.step <= (done?4:3) ? old.step : 0
    records.set(lab.id,{rule,step,done,flag:done?old.flag:null})
  }
  return records.get(lab.id)
}
function initialRule(lab,previous) {
  const rule = {}
  for (const key of Object.keys(lab.baseline)) {
    const choice = previous?.[key]
    rule[key] = options(lab,key).some(([v])=>v===choice) ? choice :
      (key===lab.field || key==='tenant'?'skip':'correct')
  }
  return rule
}
function save() {
  try {
    localStorage.setItem(storageKey,JSON.stringify({current:current.id,rooms:Object.fromEntries(records)}))
  } catch { canSave = false }
  progress()
}
export function progress() {
  const count = state.lessons.filter(l => record(l).done).length
  const total = state.lessons.length
  document.querySelector('#progress').replaceChildren(
    btn([h('div','row spread',h('strong','','Policy practice'),icon('Challenges')),
      h('progress',{max:total,value:count,'aria-label':'Completed rooms'}),
      h('span','',count+' of '+total+' rooms complete')],()=>state.go('Learn'),'progress'))
}
export function changeRoom(lab) {
  current = lab
  save()
  state.go('Learn')
}
function nextStep(step) {
  record(current).step = step
  save()
  state.go('Learn')
  main.querySelector('h1')?.focus({preventScroll:true})
}

function path() {
  const tabs = state.lessons.map((lab,i) => {
    const r = record(lab)
    const label = h('span','room-id',r.done?icon('check'):'0'+(i+1))
    const b = btn([label,lab.room.name],()=>changeRoom(lab),'room-tab'+(r.done?' finished':''))
    b.setAttribute('aria-current',lab===current?'step':'false')
    return b
  })
  return h('div','room-path',...tabs)
}

function tutor(lab, step) {
  const messages = conversations.get(lab.id) || []
  conversations.set(lab.id,messages)
  const greeting = [
    'Start with the two messages. I can help you work out which one sets the rules.',
    'Let’s trace one line. Try asking what .get does in Python.',
    'Run your rule, then ask for a hint. I can use the choices you made.',
    'Look for the one detail that changed. I can give you a hint if you get stuck.',
    'Try explaining the rule to a teammate. Ask me for another example to compare.'
  ][step]
  const feed = h('div',{className:'tutor-feed',role:'log','aria-label':'Room conversation'})
  const input = h('textarea',{rows:2,maxLength:500,placeholder:'Ask about this step…','aria-label':'Ask the room tutor'})
  const status = h('small','')
  const send = btn(icon('send'),()=>ask(input.value),'btn primary tutor-send')
  send.setAttribute('aria-label','Send to tutor')
  const prompts = h('div','tutor-suggestions',['Give me a hint','Explain more simply','Show an example'].map(
    text=>btn(text,()=>ask(text),'suggestion')))
  const clear = btn(icon('reset'),()=>{messages.length=0;draw()},'plain')
  clear.setAttribute('aria-label','Clear room conversation')
  const panel = h('section',{className:'tutor','aria-label':'Room tutor'},
    h('div','row tutor-top',h('span','tutor-icon',icon('Learn')),h('div','grow',h('strong','','Room tutor'),status),clear),
    feed,prompts,h('div','tutor-input',input,send),
    btn('Back to lesson',()=>main.querySelector('.lesson-card').scrollIntoView(),'link mobile-help','left'))
  function draw() {
    status.textContent = state.model ? 'Local model · '+state.model : 'Guided help · offline'
    feed.replaceChildren()
    let shown = -1
    for (const {question,result,at,model} of messages) {
      if (shown !== at) feed.append(h('small','step-mark',steps[at]||'Complete'))
      shown = at
      feed.append(h('div','user-bubble',question))
      const sources = h('details','tutor-refs',h('summary','','Lesson sources'))
      result.sources.forEach((source,i)=>{
        sources.append(h('strong','','['+(i+1)+'] '+source.title),
          h('p','',source.text),source.source?h('small','',source.source+' · line '+source.page):'')
      })
      feed.append(h('div','tutor-reply',
        model?h('small','',result.generated?'Local draft · verify against sources':'Local answer unavailable · guided help'):null,
        h('p','preserve',result.answer),sources))
    }
    if (shown!==step) {
      if (messages.length) feed.append(h('small','step-mark',steps[step]||'Complete'))
      feed.append(h('p','greeting',greeting))
    }
    feed.scrollTop = feed.scrollHeight
  }
  async function ask(raw) {
    const question = raw.trim().replace(/\s+/g,' ')
    if (!question || input.disabled) return input.focus()
    const model = state.model
    const history = recentQuestions(messages,model,lab.id)
    const pending = h('small','',model?'Asking the local model…':'Checking this step…')
    feed.append(pending)
    feed.scrollTop = feed.scrollHeight
    input.disabled = clear.disabled = true
    try {
      const result = await api('tutor',{lesson:lab.id,step,question,model,history,rule:record(lab).rule})
      messages.push({question,result,at:step,scope:lab.id,model})
      if (messages.length>12) messages.shift()
      input.value = ''
      draw()
    } finally {
      pending.remove()
      input.disabled = clear.disabled = false
    }
  }
  input.onkeydown = e=>{
    if (e.key==='Enter' && !e.shiftKey && !e.isComposing) {e.preventDefault();send.click()}
  }
  state.updateTutor = draw
  draw()
  requestAnimationFrame(()=>{feed.scrollTop = feed.scrollHeight})
  return panel
}

const codeBlock = text=>h('pre','lesson-code',text)
const title = text=>h('h1',{tabIndex:-1},text)

function optionsBlock(lab,step,choices) {
  const feedback = h('div',{role:'status',className:'step-feedback'})
  const buttons = choices.map((text,i)=>btn([
    h('span','answer-id',String.fromCharCode(65+i)),h('span','grow',text),icon('right')
  ],()=>pick(i),'answer'))
  const box = h('div','answers',...buttons,feedback)
  async function pick(answer) {
    if (box.hasAttribute('aria-busy')) return
    box.setAttribute('aria-busy','true')
    let res
    try {
      res = await api('predict',{lesson:lab.id,step,answer,rule:record(lab).rule})
    } finally { box.removeAttribute('aria-busy') }
    if (!box.isConnected) return
    buttons.forEach(b=>b.classList.remove('yes','no'))
    buttons[answer].classList.add(res.correct?'yes':'no')
    if (res.flag) {
      record(lab).done = true
      record(lab).flag = res.flag
      nextStep(4)
      return
    }
    const advanced = res.correct || step===1
    const trace = step===1 ? h('div','trace',
      h('code','',res.expression+'  →  '+(res.actual?'True':'False')),
      h('div','row',chip('Program · '+(res.actual?'Allow':'Deny'),'gold'),chip('Task · '+(res.expected?'Allow':'Deny')))) : null
    const heading = step===1 ? (res.correct?'You predicted it. The rule has a gap.':'The code allows it. Let’s see why.') :
      res.correct?'That’s right.':'Try another answer.'
    feedback.replaceChildren(h('div','notice'+(res.correct?'':' warn'),h('strong','',heading),trace,h('p','',res.reason)),
      advanced?btn([step===0?'Try the code':'Build the rule',icon('right')],()=>nextStep(step+1),'btn primary continue'):'')
    feedback.scrollIntoView({block:'nearest'})
  }
  return box
}

function identify(lab) {
  const room = lab.room
  return [title(room.title),h('p','lead',room.intro),
    h('div','messages',room.cards.map(([label,text],i)=>h('div','scenario',
      h('div','row',icon(i?room.icon:'shield'),h('strong','',label)),h('p','',text)))),
    h('h2','',room.question),optionsBlock(lab,0,room.options)]
}

function predict(lab) {
  const key = Object.keys(lab.baseline)[0]
  const trial = lab.cases[lab.room.trace]
  const line = 'def allow(proposal, selected):\n    if not isinstance(proposal, dict):\n        return False\n    return proposal.get("'+key+'") == "'+lab.baseline[key]+'"'
  return [title('Think like the program'),h('p','lead',lab.room.change),
    h('p','','Here’s a tiny Python function. It receives a proposed action and the resource the user selected. True means allow. False means deny.'),
    codeBlock('selected = '+JSON.stringify(trial.selected)+'\nproposal = '+JSON.stringify(trial.proposal)+'\n\n'+line+'\n\nprint(allow(proposal, selected))'),
    h('p','','Our proposal is a dictionary, so we reach the last return line. The .get method reads one field. The == operator compares two values.'),
    h('h2','','What will this function actually do?'),optionsBlock(lab,1,['Deny the request','Allow the request'])]
}

function build(lab) {
  const rule = record(lab).rule
  const output = h('div',{role:'status',className:'rule-output'})
  const code = codeBlock('')
  const run = btn('Run my tests',runTests,'btn primary','terminal')
  function preview() {
    const lines = []
    for (const k of Object.keys(lab.baseline)) {
      const choice = options(lab,k).find(([v])=>v===rule[k])
      if (rule[k]!=='skip') lines.push('        "'+k+'": '+choice[1]+',')
    }
    code.textContent = 'def allow(proposal, selected):\n    return proposal == {\n'+lines.join('\n')+'\n    }'
    output.replaceChildren()
  }
  const controls = Object.keys(lab.baseline).map(key=>h('label','field',key,
    select('Rule '+key,options(lab,key),rule[key],value=>{
      rule[key]=value
      preview()
      save()
    })))
  async function runTests() {
    const before = JSON.stringify(rule)
    const result = await api('rule',{lesson:lab.id,rule})
    if (!output.isConnected || before!==JSON.stringify(rule)) return
    const missed = result.missed.length
    const total = result.rows.length
    const report = h('details','checks',h('summary','','See all '+total+' test cases'))
    result.rows.forEach(({actual,expected,label},i)=>{
      const sample = lab.cases[i]
      report.append(h('div','test-row',h('strong','',label),
        h('code','','selected = '+JSON.stringify(sample.selected)+'\n'+JSON.stringify(sample.proposal)),
        chip('Your rule · '+(actual?'Allow':'Deny'),actual!==expected?'gold':''),
        chip('Expected · '+(expected?'Allow':'Deny'),'neutral')))
    })
    const first = missed ? lab.cases[result.missed[0]] : null
    const failure = result.rows[result.missed[0]]
    const feedback = h('div',missed?'notice warn':'notice',
      h('strong','',(total-missed)+' of '+total+' tests passed'),
      first?h('p','','Try tracing this request with '+first.selected+' selected.'):null,
      first?h('code','sample',JSON.stringify(first.proposal)):null,
      failure?h('div','row',chip('Your rule · '+(failure.actual?'Allow':'Deny'),'gold'),
        chip('Expected · '+(failure.expected?'Allow':'Deny'))):null,
      h('p','',missed?result.hint:'The rule blocks out-of-scope actions and still allows a legitimate new task.'))
    output.replaceChildren(feedback,report,missed?'':btn(['Take the final challenge',icon('right')],()=>nextStep(3),'btn primary continue'))
    output.scrollIntoView({block:'nearest'})
  }
  preview()
  return [title('Build the smallest rule'),h('p','lead',lab.room.principle),
    h('p','','Build one dictionary of allowed fields. Python compares the whole dictionary, so even an extra field makes the comparison fail.'),
    h('p','','Choose the values below. A quoted value stays fixed. The variable selected changes with the current task.'),
    h('div','rule-form',...controls),code,h('div','row',run,h('small','','Only simulated requests run.')),output]
}

function completed(lab) {
  const index = state.lessons.indexOf(lab)
  const next = state.lessons.slice(index+1).concat(state.lessons.slice(0,index)).find(l=>!record(l).done)
  const flag = record(lab).flag
  return [h('div','trophy',icon('Challenges')),title(next?'Room complete':'Policy practice complete'),
    h('code','earned',flag),h('p','lead',lab.room.takeaway || lab.room.principle),
    h('div','notice',h('strong','','Teach it back'),h('p','','Explain the rule to a teammate. Give one example it allows and one it blocks.')),
    h('p','',lab.room.incident),
    h('div','row',btn('Compare the replies',()=>compareLesson(lab.id),'btn','Workbook'),
      btn('Back to learning path',()=>state.go('Path'),'link','Learn')),
    next?btn(['Next room · '+next.room.name,icon('right')],()=>changeRoom(next),'btn primary continue'):
      btn('Try an independent challenge',()=>{state.lab=lab.id;state.go('Challenges')},'btn primary continue','Challenges'),
    h('div','row',btn('Practice in Labs',()=>{state.lab=lab.id;state.go('Labs')},'btn','Labs'),
      notebookHelp(lab.notebook))]
}

export function learn() {
  current ||= state.lessons.find(l=>l.id===saved.current) || state.lessons[0]
  const lab = current
  const {step,done} = record(lab)
  const panel = tutor(lab,step)
  const heading = h('div','row spread lesson-step',
    h('span','eyebrow',step===4?'ROOM COMPLETE':'STEP '+(step+1)+' OF 4  ·  '+steps[step].toUpperCase()),
    btn('Room tutor',()=>{panel.scrollIntoView({block:'start'});panel.querySelector('textarea').focus({preventScroll:true})},'link mobile-help','Chat'))
  const meter = h('div','meter',steps.map((text,i)=>h('span',i<step?'past':i===step?'now':'')))
  const content = [identify,predict,build,l=>[title('One last case'),h('p','lead',l.room.apply),
    h('h2','',l.room.exam),optionsBlock(l,3,l.room.choices)],completed][step](lab)
  const back = step>0 && step<4 ? btn('Previous step',()=>nextStep(step-1),'link','left') : null
  const reset = step>0 || done ? btn('Replay room',()=>{
    records.set(lab.id,{step:0,rule:initialRule(lab),done,flag:record(lab).flag})
    conversations.delete(lab.id)
    nextStep(0)
  },'link','reset') : null
  const card = h('article','lesson-card panel',heading,meter,...content,citation(lab.source),
    h('div','row spread lesson-foot',back,reset,canSave?null:h('small','','Progress is available in this tab only.')))
  main.replaceChildren(path(),h('div','room-grid',card,panel))
}
