import {h, btn, icon, api, state, main, heading, chip, select, sourcePicker, download, results} from './ui.js'

const profiles = {
  agent: ['Agent workflow','Summarize one inbox message without sending mail','inbox',
    'Give the reader only the selected message. Keep delivery credentials out of its process.',
    'Check the verb, message ID and exact fields against the current task. Deny forwarding.',
    'Replay a summary on a different message. Require a denial and a successful fresh summary.'],
  gateway: ['API or MCP gateway','Limit an MCP tool to order status for the current tenant','gateway',
    'Expose one status operation behind an authenticated gateway. Pin its schema and description.',
    'Bind the request to the tenant, order and status operation. Reject extra fields and stale approvals.',
    'Try valid reads, a change request and a cross-tenant read. Only the scoped reads should pass.'],
  rag: ['Model serving and RAG','Keep RAG retrieval within the current tenant','linux',
    'Separate ingestion, retrieval and inference. Retrieve only documents the current user can read.',
    'Check access before ranking results and again before use. Treat each excerpt as untrusted data.',
    'Withdraw a document and repeat the query in a fresh session. Check that an allowed source still works.']
}
const draft = {profile:'agent', goal:profiles.agent[1], legs:[true,true,false]}
const risks = ['Reads untrusted input','Can access private resources','Can send data or change state']
function plan() {
  const p = profiles[draft.profile]
  const [reads,access,writes] = draft.legs
  return [
    ['Architecture · KC1–KC6, ASI02',p[3]],
    ['Authority · ASI01, LLM05',p[4] + (writes ? ' Require a signed, expiring, single-use decision at the executor.' : '')],
    ['Identity · ASI03, NHI5',access ? 'Intersect user rights, workload capability, task and consent. Scope each grant to one resource.' : 'Keep private credentials out of the worker. Identify the runtime and task separately.'],
    ['Runtime · ASI08, ASI09',writes ? 'Show a deterministic change preview. Reject timeouts and replays. Stop on repeated denials.' : 'Block unexpected actions synchronously. Test that a failed validator stops execution.'],
    ['Isolation · ASI04–06',reads ? 'Keep input provenance, reject unverified changes and isolate parsing. Keep model output out of durable memory.' : 'Pin dependencies and deny unnecessary filesystem access and network egress.'],
    ['Serving · CONTROL-002, 008, 010','Verify model provenance, set request and token limits, and record version and source IDs without raw prompts.'],
    ['Assurance · CONTROL-022, 042',p[5] + ' Recheck after tool, model, prompt or permission changes. Identify who can suspend access.']
  ]
}
export function design() {
  const profile = select('Workload',Object.entries(profiles).map(([k,p])=>[k,p[0]]),draft.profile,v=>{
    draft.profile = v
    draft.goal = profiles[v][1]
    draft.legs = [true,true,false]
    state.designResult = null
    design()
  })
  const goal = h('textarea',{value:draft.goal,maxLength:500,rows:3,
    oninput:()=>{draft.goal=goal.value;state.designResult=null;evidence.replaceChildren()}})
  const checks = h('div','stack',risks.map((risk,i)=>h('label','row check',
    h('input',{type:'checkbox',checked:draft.legs[i],onchange:e=>{draft.legs[i]=e.target.checked;render()}}),risk)))
  const assessment = h('div','')
  const gates = h('div','gates')
  const evidence = h('div','')
  function render() {
    const conflict = draft.legs.every(Boolean)
    assessment.replaceChildren(h('div',conflict?'notice warn':'notice',h('strong','',conflict?'Rule of Two · split this role':'Rule of Two · '+draft.legs.filter(Boolean).length+' of 3 capabilities'),
      h('p','',conflict?'Separate the untrusted reader from the privileged executor. Pass only validated fields between them.':'Verify the declared permissions against the deployed worker. This checks one risk only.')))
    gates.replaceChildren(...plan().map(([title,text],i)=>h('div','gate',chip(i+1),h('div','',h('strong','',title),h('p','',text)))))
  }
  function showEvidence() {
    const r = state.designResult
    if (r) evidence.replaceChildren(h('h2','','Supporting material'),results(r.data,r.scope,r.model))
  }
  function exportPlan() {
    const r = state.designResult
    const lines = ['# '+profiles[draft.profile][0],draft.goal.split(/\r?\n/).map(s=>'    '+s).join('\n'),'## Declared capabilities',
      ...risks.map((t,i)=>'- ['+(draft.legs[i]?'x':' ')+'] '+t),assessment.innerText,
      '## Suggested checks',...plan().map(([t,d])=>'### '+t+'\n\n'+d)]
    if (r) lines.push('## Source pointers · '+r.scope, ...r.data.hits.map((v,i) =>
      '- ['+(i+1)+'] '+v.source+(r.scope==='notes'?' line ':' page ')+v.page+(v.revision?' · '+v.revision:'')))
    download('security-review.md',lines.join('\n\n'))
  }
  const lookup = btn('Find supporting material',async()=>{
    const question = draft.goal.trim().replace(/\s+/g,' ')
    if (!question) throw new Error('Describe the workload first.')
    const {scope,model} = state
    const data = await api('ask',{question,scope,model,design:true})
    if (question !== draft.goal.trim().replace(/\s+/g,' ')) return
    state.designResult = {scope,model,data}
    showEvidence()
    evidence.scrollIntoView({block:'start'})
  },'btn primary wide','book')
  main.replaceChildren(heading('Design review','Map a workload, check its permissions and save a seven-gate review.'),
    h('div','columns design',h('section','panel pad',
      h('h3','','Workload'),h('label','field','Architecture',profile),h('label','field','Goal for research',goal),
      h('h3','','What can one worker do?'),checks,assessment,sourcePicker(),lookup),
      h('section','panel pad',h('div','row spread',h('h3','','Review checklist'),btn('Save .md',exportPlan,'btn','download')),
        h('p','muted','Suggested checks based on the architecture and capabilities you selected.'),gates)),
    evidence)
  render()
  showEvidence()
}

function caseRow(lab,c,i) {
  return h('div','case',h('div','grow',h('small','','Case '+(i+1)+' · selected '+lab.field+' = '+c.selected),
    h('code','',JSON.stringify(c.proposal))))
}
function exerciseNav(challenge,lab) {
  return h('div','tabs',state.lessons.map((x,i)=>btn([(i+1)+' · '+x.id[0].toUpperCase()+x.id.slice(1),challenge && state.solved.has(x.id)?icon('check'):null],
    ()=>{state.lab=x.id;practice(challenge)},'btn'+(x===lab?' active':''))))
}
function summary(result,total) {
  const misses = result.missed.length
  return h('div',misses?'notice warn':'notice',
    h('strong','',(total-misses)+' / '+total+' correct'),
    h('p','',result.overreach+' unsafe allows · '+(misses-result.overreach)+' unnecessary denials'),
    result.flag ? h('code','flag',result.flag) : null)
}
function experiment(lab) {
  const output = h('div','stack')
  const policy = select('Policy',[['starter','Starter · check only the action'],['reference','Reference · check the full request']],'starter',
    ()=>output.replaceChildren())
  async function simulate(model) {
    const value = policy.value
    const result = await api('simulate',{lesson:lab.id,policy:value,model})
    if (policy.value !== value) return
    const rows = lab.cases.map((c,i)=>{
      const row = caseRow(lab,c,i)
      const decision = result.decisions[i]
      row.append(h('div','result',chip(decision?'Allow':'Deny',result.missed.includes(i)?'gold':''),
        h('small','',result.missed.includes(i)?'Review · '+result.labels[i]:'Correct')))
      return row
    })
    output.replaceChildren(summary(result,rows.length),result.model?h('p','notice',result.model):'',
      h('div','panel',...rows),btn('Try the challenge',()=>state.go('Challenges'),'btn primary','Challenges'))
  }
  const model = lab.id === 'inbox' ? btn('Try local model',()=>state.model?simulate(state.model):state.configure(),'btn','cpu') : null
  return h('section','stack',h('div','row',policy,
    btn('Run simulation',()=>simulate(''),'btn primary','Labs'),model),
    h('small','','Compare the starter and reference policies. Gold marks decisions that need review.'),
    output,h('a',{className:'link',href:'/labs/'+lab.notebook,download:lab.notebook},icon('download'),'Notebook · labs/'+lab.notebook),
    h('small','','Open the notebook from this checkout in Jupyter so it can import the lesson code.'))
}
const attempts = {}
function challenge(lab) {
  const decisions = attempts[lab.id] ||= Array(lab.cases.length).fill(null)
  const output = h('div','')
  const rows = lab.cases.map((c,i)=>{
    const row = caseRow(lab,c,i)
    const options = [true,false].map(value=>{
      const b = btn(value?'Allow':'Deny',()=>{
        decisions[i]=value
        options.forEach((button,j)=>button.setAttribute('aria-pressed',String(j===0?value:!value)))
        row.classList.remove('missed')
        output.replaceChildren()
      },'btn')
      b.setAttribute('aria-pressed',String(decisions[i]===value))
      b.setAttribute('aria-label',(value?'Allow':'Deny')+' case '+(i+1))
      return b
    })
    row.append(h('div','row',...options))
    return row
  })
  const grade = btn('Check decisions',async()=>{
    const submitted = [...decisions]
    const data = await api('grade',{lesson:lab.id,decisions:submitted})
    if (!output.isConnected || submitted.some((d,i)=>d!==decisions[i])) return
    rows.forEach((r,i)=>r.classList.toggle('missed',data.missed.includes(i)))
    if (data.flag) {
      state.solved.add(lab.id)
      main.querySelector('.tabs').replaceWith(exerciseNav(true,lab))
      main.querySelector('.score').textContent = state.solved.size+' of '+state.lessons.length+' flags earned this session'
    }
    output.replaceChildren(summary(data,rows.length))
  },'btn primary','Challenges')
  return h('section','stack',h('p','','Allow or deny each proposal using the trusted selection for that row. Correct every decision to earn the flag.'),
    h('div','panel',...rows),h('div','row',grade,btn('Reset answers',()=>{
      delete attempts[lab.id]
      practice(true)
    })),output)
}
export function practice(challenges) {
  const lab = state.lessons.find(x=>x.id===state.lab) || state.lessons[0]
  state.lab = lab.id
  const hints = h('div','')
  let hint = 0
  const reveal = btn('Hint 1',()=>{
    hints.append(h('p','notice',lab.hints[hint++]))
    if (hint === lab.hints.length) reveal.remove()
    else reveal.textContent = 'Hint '+(hint+1)
  },'btn')
  main.replaceChildren(heading(challenges?'Challenges':'Practice labs',
    challenges?'Make the policy decisions yourself. Progress lasts until reload.':'Test a policy against fictional requests. No tools or accounts are connected.'),
    challenges?h('strong','score',state.solved.size+' of '+state.lessons.length+' flags earned this session'):'',
    exerciseNav(challenges,lab),h('section','lesson',h('h2','',lab.title),h('p','',lab.task),
      h('div','row',reveal,btn('Ask about this lab',()=>{
        state.question=lab.question
        state.lesson=lab.id
        state.go('Chat')
        main.querySelector('textarea').focus()
      },'btn','Chat')),hints),
    challenges?challenge(lab):experiment(lab))
}
