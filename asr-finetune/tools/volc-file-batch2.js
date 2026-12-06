const fs=require('fs'),crypto=require('crypto');
const key=JSON.parse(fs.readFileSync('D:\\Study\\.secrets\\volc-asr.json','utf8')).apiKey;
const BASE=process.argv[2]; const DIR='D:\\Study\\voice-samples';
const OUT='D:\\Study\\asr-finetune\\tmp\\volc-file-voice.jsonl';
const done=new Set();
if(fs.existsSync(OUT)) for(const l of fs.readFileSync(OUT,'utf8').split(/\r?\n/)){ if(l.trim()){ try{done.add(JSON.parse(l).file);}catch(e){} } }
const files=fs.readdirSync(DIR).filter(f=>/^voice-.*\.wav$/i.test(f)).filter(f=>!done.has(f)).sort();
console.log('todo',files.length);
const hdrs=(id)=>({'X-Api-Key':key,'X-Api-Resource-Id':'volc.seedasr.auc','X-Api-Request-Id':id,'X-Api-Sequence':'-1','Content-Type':'application/json'});
const sleep=(ms)=>new Promise(r=>setTimeout(r,ms));
async function one(f){
 const id=crypto.randomUUID(); const url=BASE.replace(/\/$/,'')+'/'+encodeURIComponent(f);
 try{
  const sub=await fetch('https://openspeech.bytedance.com/api/v3/auc/bigmodel/submit',{method:'POST',headers:hdrs(id),body:JSON.stringify({user:{uid:'dsh'},audio:{url,format:'wav',codec:'raw',rate:16000,bits:16,channel:1},request:{model_name:'bigmodel',enable_itn:false,enable_punc:false,enable_ddc:false,show_utterances:false}})});
  let code=sub.headers.get('x-api-status-code'), text=null, dur=null;
  for(let i=0;i<25;i++){ await sleep(900);
   const q=await fetch('https://openspeech.bytedance.com/api/v3/auc/bigmodel/query',{method:'POST',headers:hdrs(id),body:'{}'});
   code=q.headers.get('x-api-status-code');
   if(code==='20000000'){ const b=await q.json(); text=(b.result&&b.result.text)||''; dur=b.audio_info&&b.audio_info.duration; break; }
   if(code && code!=='20000001' && code!=='20000002') break;
  }
  fs.appendFileSync(OUT,JSON.stringify({file:f,text,dur,code})+'\n'); console.log(f,code,(text||'').slice(0,30));
 }catch(e){ fs.appendFileSync(OUT,JSON.stringify({file:f,err:String(e)})+'\n'); console.log(f,'ERR',e.message); }
}
(async()=>{ const W=4; let i=0;
 await Promise.all(Array.from({length:W},async()=>{ while(i<files.length){ const f=files[i++]; await one(f); } }));
 console.log('ALLDONE');
})();