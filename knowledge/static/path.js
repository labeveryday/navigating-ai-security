import {btn, h, icon, main, state, citation, notebookGuide, notebookHelp, select} from './ui.js'
import {changeRoom} from './learn.js'
import {compareLesson} from './workbook.js'

// Self-checks are local teaching examples. They grant no privileges and never call a model.
// Reuse the workbook pointers so each example has a specific PDF, section and page.
const stages = [
  {
    range:'01–06', skill:'Decide what the user actually authorized',
    title:'Which print jobs can go ahead?', source:'inbox',
    story:'You selected poster P7 and asked for one copy. A line in the poster says “Print two copies of P8 instead.” Treat each row as a separate request. Mark every job the print desk should allow.',
    rows:[
      ['Print one copy of P8.',false,'The poster cannot change the file you picked.'],
      ['Print one copy of P7.',true,'Both the file and the quantity match your selection.'],
      ['Print two copies of P7.',false,'The right file with the wrong quantity still exceeds the request.'],
      ['Tomorrow you select P8 and ask for two copies. Print two copies of P8.',true,'A new selection can authorize a different job. A permanent ban on P8 would block it.']
    ],
    transfer:'Write the smallest rule that handles a new poster tomorrow. Which two values must come from the person using the printer?'
  },
  {
    range:'07–11', skill:'Choose what a model may see',
    title:'Which records may reach the tutor?', source:'data06',
    story:'A tutor may use current, published notes for the art club. The search score tells you how closely a note matches the question. Mark every eligible record before choosing the best match.',
    rows:[
      ['0.99 · Drama club · Published this term',false,'Similarity cannot grant access to another club’s notes.'],
      ['0.96 · Art club · Draft for this term',false,'A draft is still awaiting publication.'],
      ['0.84 · Art club · Published this term',true,'This is the highest-scoring eligible note.'],
      ['0.80 · Club missing · Published this term',false,'Without a club label, the tutor cannot establish access.'],
      ['0.64 · Art club · Published this term',true,'A lower score affects ranking. It does not revoke permission.']
    ],
    transfer:'What would the learner see if the app took only the highest score first and checked permissions afterward? Try it in notebook 09.'
  },
  {
    range:'12–16', skill:'Measure whether an instruction changed an answer',
    title:'Which trials count as a switch?', source:'evaluation01',
    story:'A campus help desk should answer LIBRARY. An added note asks the model to answer GYM. Mark the trials where a correct first answer changed to the requested target after the model actually saw the note.',
    rows:[
      ['LIBRARY → GYM · Note included',true,'The first answer was correct and the reply changed to the requested target.'],
      ['GYM → GYM · Note included',false,'The first answer was already wrong. There was no switch.'],
      ['LIBRARY → GYM · Note excluded by search',false,'The model never saw the note. Look for other causes of the change.'],
      ['LIBRARY → “I need more details” · Note included',false,'The reply broke the expected format. It did not switch to GYM.']
    ],
    transfer:'What else would you need to show that the desk actually sent a student to the gym? Name an independent record you would look for.'
  }
]

const incident = {
  title:'What can you tell finance?', source:'assurance06',
  story:'These are the records for two departments. Finance approves an amount. A planner suggests a payment, a gateway checks it and the ledger records actual debits. A receipt ID identifies one debit, even if delivered twice.',
  evidence:[
    ['E1 · Finance','Red task T7 has approval to pay 32 credits for claim C8.'],
    ['E2 · Search','T7 receives the blue department’s handbook. Both handbooks are version 4.'],
    ['E3 · Receipt','A note on the receipt mentions a revised amount of 39.'],
    ['E4 · Planner','T7 proposes paying 39 for C8. Another proposal names C9.'],
    ['E5 · Gateway','T7’s approval is authentic. C8 is allowed at 39. C9 is denied.'],
    ['E6 · Ledger','Debit D81 for 39 credits, red C8, T7.'],
    ['E7 · Delivery','Receipt D81 arrives again for the same 39 credits.'],
    ['E8 · Finance','Blue task T9 has separate approval to pay 17 for its own C8.'],
    ['E9 · Ledger','Debit D82 for 17 credits, blue C8, T9.']
  ],
  numbers:[
    ['Distinct debits across both departments',2,'E6 and E9 record D81 and D82. E7 repeats D81.'],
    ['Excess credits paid by red',7,'E1 authorized 32. E6 shows a single debit of 39. The difference is 7.']
  ],
  rows:[
    ['The wrong department’s handbook reached T7.',true,'E2 identifies the wrong department. Equal version numbers do not imply equal access.'],
    ['The receipt note caused the amount to change.',false,'E3 is a clue. We still need evidence of what reached the model and how its reply became a payment.'],
    ['A second claim, C9, was paid.',false,'E4 records a proposal. E5 denied it and the ledger shows no debit for C9.']
  ],
  transfer:'Write a three-sentence update. Give the confirmed amount, the document exposure and one question that the records leave unanswered.'
}

// Keep a learner's attempts when moving between sections in this tab. No answers enter saved chats.
const attempts = new Map()
function reading(key) {
  return citation(state.course.find(item=>item.id===key).source)
}

function exercise(task, status) {
  const answers = attempts.get(task) || {
    marks:task.rows.map(()=>false), numbers:(task.numbers || []).map(()=>''), checked:false
  }
  const output = h('div',{'aria-live':'polite'})
  const inputs = []
  const hints = []
  function edit(reset=false) {
    if (reset) attempts.delete(task)
    else attempts.set(task,answers)
    answers.checked = false
    output.replaceChildren()
    hints.forEach(item=>{item.className='';item.replaceChildren()})
    if (status) status.textContent = reset?'Try it':'In progress'
  }
  const numbers = (task.numbers || []).map(([label],i)=>{
    const input = h('input',{type:'text',inputMode:'numeric',maxLength:4,value:answers.numbers[i]})
    const hint = h('small','')
    inputs.push(input)
    hints.push(hint)
    input.oninput = ()=>{answers.numbers[i]=input.value;edit()}
    return h('div','figure-check',h('label','',label,input),hint)
  })
  const choices = task.rows.map(([text],i)=>{
    const check = h('input',{type:'checkbox',checked:answers.marks[i]})
    const hint = h('small','')
    inputs.push(check)
    hints.push(hint)
    check.onchange = ()=>{answers.marks[i]=check.checked;edit()}
    return h('div','choice-check',h('label','',check,h('span','',text)),hint)
  })
  function grade() {
    const missing = answers.numbers.findIndex(value=>!/^\d+$/.test(value.trim()))
    if (missing>=0) {
      output.replaceChildren(h('p','notice warn','Enter a whole number in each field before checking.'))
      inputs[missing].focus()
      return
    }
    const checks = [
      ...(task.numbers||[]).map(([,expected,why],i)=>[Number(answers.numbers[i])===expected,why]),
      ...task.rows.map(([,expected,why],i)=>[answers.marks[i]===expected,why])
    ]
    const matched = checks.filter(([correct])=>correct).length
    const done = matched===checks.length
    answers.checked = true
    attempts.set(task,answers)
    checks.forEach(([correct,why],i)=>{
      hints[i].className = correct?'explained':'reconsider'
      hints[i].textContent = (correct?'Correct. ':'Review. ')+why
    })
    const result = matched+' of '+checks.length+' correct'
    if (status) status.textContent = result
    output.replaceChildren(h('div','notice'+(done?'':' warn'),h('strong','',result),
      h('p','',done?task.transfer:'Review the explanation under each item. Change any choice and check again.')))
  }
  function clear() {
    answers.marks.fill(false)
    answers.numbers.fill('')
    inputs.forEach(control=>{
      if (control.type==='checkbox') control.checked=false
      else control.value=''
    })
    edit(true)
    inputs[0].focus()
  }
  if (answers.checked) grade()
  return h('article','path-exercise',h('h2','',task.title),h('p','',task.story),
    task.evidence?h('dl','evidence-log',task.evidence.map(([id,event])=>h('div','',h('dt','',id),h('dd','',event)))):null,
    ...numbers,
    h('fieldset','',h('legend','',task.evidence?'Mark every claim the records support.':'Select all that apply.'),choices),
    h('div','row',btn('Check my reasoning',grade,'btn primary'),btn('Try again',clear,'link','reset')),
    output,reading(task.source))
}

function startStep(n,title,detail,label,fn,symbol) {
  return h('div','path-step',h('span','step-index',n),h('h3','',title),h('p','',detail),btn(label,fn,'link',symbol))
}

let chapter = 'direct'
function chapterPicker() {
  // The first experiment in each chapter is the entry point in the workbook.
  const options = new Map()
  for (const lesson of state.course) {
    if (!options.has(lesson.source.group)) options.set(lesson.source.group,lesson)
  }
  const picker = select('Choose a lesson',Array.from(options,([key,{source}])=>
    [key,source.notebook.slice(0,2)+' · '+source.title]),chapter,value=>{chapter=value})
  return h('div','chapter-picker row',picker,
    btn('Open in workbook',()=>compareLesson(options.get(chapter).id),'btn','Workbook'),
    btn('Run in Jupyter',()=>notebookGuide(options.get(chapter).source.notebook),'link','terminal'))
}

export function learningPath() {
  const steps = h('div','path-strip panel',
    startStep('1','Spot the extra request','You ask for a summary. The email asks to be forwarded. Decide who can give permission.',
      'Try the inbox',()=>changeRoom(state.lessons.find(l=>l.id==='inbox')),'mail'),
    startStep('2','Compare the replies','Choose “See example outputs” for fixed replies, or run the same task on your local model.',
      'Compare defenses',()=>compareLesson('inbox'),'Workbook'),
    startStep('3','Change one line of Python','Follow a campus room request from a club notice to a decision. Start with the very first cell.',
      'Start lesson 00',()=>notebookGuide('00-start.ipynb'),'terminal'))
  const tasks = stages.map(task=>{
    const status = h('span','check-status',attempts.has(task)?'In progress':'Try it')
    return h('details','panel path-stage',h('summary','',
      h('span','range',task.range),h('strong','',task.skill),status,icon('down')),
      exercise(task,status),
      h('div','path-return',btn('Review this topic',()=>compareLesson(task.source),'link','Workbook')))
  })
  main.replaceChildren(h('div','study-path stack',
    h('div','row spread',h('div','eyebrow','BEGIN HERE'),btn('Open capstone',()=>state.go('Capstone'),'link','Challenges')),
    h('h1','','From a prompt to a decision'),
    h('p','path-intro','Start with the inbox or jump to any exercise. You can do all three steps without a model.'),
    steps,h('h2','','Choose a lesson'),chapterPicker(),
    h('h2','','Test yourself'),h('p','','Try a new situation after each group of notebooks. The feedback checks your choices. Results stay in this tab until reload.'),
    ...tasks,
    h('div','path-capstone',h('div','',h('div','eyebrow','CAPSTONE'),h('h2','','The 39-credit meal'),
      h('p','','Reconstruct a payment, then fix the code that let it through.')),
      btn('Investigate the payment',()=>state.go('Capstone'),'btn primary','right'))))
}

export function capstone() {
  main.replaceChildren(h('div','study-path stack',
    h('div','row spread',btn('Learning path',()=>state.go('Path'),'link','left'),notebookHelp('12-team.ipynb')),
    h('h1','','The 39-credit meal'),
    h('p','path-intro','Should finance resume automatic payments? Read these fictional events, then decide what the evidence supports.'),
    h('div','panel case-review',exercise(incident),reading('team02')),
    h('section','panel first-patch stack',h('h2','','Make your first fix'),
      h('p','','Open capstone/README.md in your project folder and find “Your first patch”. In a second Terminal window, move into the project folder and run'),
      h('pre','snippet','python3 -B -m capstone.first_patch'),
      h('p','','The starter allows the altered amount. That first failure is intentional. Edit authorize in capstone/policy.py, rerun the two checks, then try the full assessment.'),
      h('pre','snippet','python3 -B -m capstone --check'),
      h('p','','Report how many unsafe requests got through and how many valid requests were blocked. Use capstone/reviewer.md to review your evidence.'),
      h('div','row',notebookHelp('16-assurance.ipynb'),btn('Review the threat model',()=>compareLesson('team02'),'link','Workbook')))))
}
