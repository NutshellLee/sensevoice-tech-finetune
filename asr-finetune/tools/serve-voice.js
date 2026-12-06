const http=require('http'),fs=require('fs'),path=require('path');
const D='D:\\Study\\voice-samples';
http.createServer((req,res)=>{
 const u=new URL(req.url,'http://x');
 const name=path.basename(decodeURIComponent(u.pathname));
 if(!/^voice-.*\.wav$/i.test(name)){ res.writeHead(404); res.end('no'); return; }
 const p=path.join(D,name);
 if(!fs.existsSync(p)){ res.writeHead(404); res.end('no'); return; }
 const st=fs.statSync(p); res.writeHead(200,{'Content-Type':'audio/wav','Content-Length':st.size});
 fs.createReadStream(p).pipe(res);
}).listen(8765,'127.0.0.1',()=>console.log('serving 8765'));
