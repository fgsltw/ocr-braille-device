// Run with node tests/reading_flow.cjs. Simulate the Pi and speech completion independently.
const assert = require('node:assert/strict')
const vm = require('node:vm')
const html = require('node:fs').readFileSync(__dirname + '/../braille_reader/voice.html', 'utf8')
const js = html.split('<script>').pop().split('</script>')[0]
new vm.Script(js)
function section(start, end) {
  const offset = js.indexOf(start)
  return js.slice(offset, js.indexOf(end, offset))
}
async function test(lowerFirst, coaching) {
  const messages = [], commands = [], spoken = []
  let state, finish
  const ctx = {
    coaching, linked:true, tts:true, rec:null, mode:'read', serial:0, version:1,
    seq:0, index:-1, bookToken:0, captureNotice:null, waiting:false, marks:{},
    cells:[{label:'가',sentence:'가'}, {label:'나',sentence:'나'}],
    resetTurn:()=>++ctx.serial, requestPi:async()=>state, sendPi:c=>commands.push(c),
    readPhrase:(text,lead,done)=>{spoken.push(text);finish=done},
    inform:t=>messages.push(t), show(){}, $:()=>({}), setTimeout(){}
  }
  vm.runInNewContext(section('function readVoice(', 'const linked')+
    section('let ending=null','let bookToken=')+
    section('function markSentences(', 'const client='),ctx)
  const cells = [0,1,2,3].map(sourcePos=>({sourcePos}))
  ctx.markSentences('가.나!',cells)
  assert.deepEqual(cells.map(c=>c.sentence),[undefined,'가.',undefined,'나!'])
  async function poll(index,auto,finished=false) {
    state={seq:ctx.seq+1,version:1,index,auto,finished,count:2,dots:[],char:index===1?'가':'나',
      message:finished?'읽기 완료':auto?'':'자동 읽기 정지'}
    await ctx.pollPi()
  }
  await poll(1,true)
  await poll(1,false)
  assert.deepEqual(messages,[])
  finish()
  assert.match(messages[0],coaching?/계속이라고/ : /재생/)
  assert.deepEqual(commands,['auto_stop'])
  ctx.readVoice('계속')
  assert.deepEqual(commands,['auto_stop','auto_start'])
  await poll(2,true)
  if(lowerFirst)await poll(2,false,true)
  else finish()
  assert.equal(messages.length,1)
  if(lowerFirst)finish()
  else await poll(2,false,true)
  assert.deepEqual(spoken,['가','나'])
  assert.equal(messages[1],'독서를 마쳤습니다.')
}
Promise.all([test(true,true),test(false,true),test(false,false)]).then(()=>console.log('OK'))
