import base64,json,os,secrets,shutil,subprocess,sys,threading,uuid,webbrowser
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parent;PORT=8765;TOKEN=secrets.token_urlsafe(32)
for d in ['jobs','audio-output']:(ROOT/d).mkdir(exist_ok=True,mode=0o700)
os.chmod(ROOT/'jobs',0o700)
# Only temporary job material is removed; exported audio is retained.
lock=threading.Lock();state={'status':'idle','message':'Ready. Choose a voice and enter your narration.'};process=None

def run_job(job):
 global state,process
 try:
  if state['status']=='cancelled':return
  with open(job/'log.txt','w') as log:
   process=subprocess.Popen([sys.executable,str(ROOT/'worker.py'),str(job)],stdout=log,stderr=log,cwd=ROOT)
   code=process.wait(timeout=1800)
  if state['status']=='cancelled':return
  if code:
   text=(job/'log.txt').read_text(errors='replace');message='Generation failed. Try a short sentence and check your recording.'
   for row in reversed(text.splitlines()):
    try:message=json.loads(row).get('error',message);break
    except (ValueError,AttributeError):pass
   state={'status':'error','message':message}
  else:state={'status':'done','message':'Your narration is ready. Preview it below.','audio':f'/audio/{job.name}.wav'}
 except subprocess.TimeoutExpired:
  if process:process.kill();process.wait()
  state={'status':'error','message':'Generation took too long. Try a shorter narration.'}
 except Exception as e:state={'status':'error','message':str(e)}
 finally:
  process=None;shutil.rmtree(job,ignore_errors=True);lock.release()

class Handler(BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 def reply(self,status,data,kind='application/json'):
  if isinstance(data,dict):data=json.dumps(data).encode()
  elif isinstance(data,str):data=data.encode()
  self.send_response(status);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer');self.send_header('Content-Security-Policy',"default-src 'self'; connect-src 'self'; script-src 'self'; style-src 'self'; media-src 'self' blob:; img-src 'self' data:; frame-ancestors 'none'");self.end_headers();self.wfile.write(data)
 def host_ok(self):return self.headers.get('Host') in (f'127.0.0.1:{PORT}',f'localhost:{PORT}')
 def do_GET(self):
  if not self.host_ok():return self.reply(403,{'error':'Local access only.'})
  path=urlparse(self.path).path
  if path=='/api/state':
   result=dict(state)
   if result['status']=='running':
    progress=ROOT/'jobs'/result['id']/'progress.txt'
    if progress.exists():result['message']=progress.read_text()
   return self.reply(200,result)
  if path=='/api/config':return self.reply(200,{'token':TOKEN,'ready':(ROOT/'models'/'clone'/'.ready').exists(),'models':{x:(ROOT/'models'/x/'.ready').exists() for x in ['clone','preset']}})
  files={'/':('index.html','text/html; charset=utf-8'),'/app.js':('app.js','application/javascript'),'/style.css':('style.css','text/css')}
  if path in files:
   name,typ=files[path];return self.reply(200,(ROOT/name).read_bytes(),typ)
  if path.startswith('/audio/'):
   name=path.removeprefix('/audio/')
   if len(name)!=36 or not name.endswith('.wav') or any(c not in '0123456789abcdef' for c in name[:-4]):return self.reply(404,{})
   f=ROOT/'audio-output'/name
   if f.exists():return self.reply(200,f.read_bytes(),'audio/wav')
  self.reply(404,{'error':'Not found'})
 def do_POST(self):
  global state
  if not self.host_ok() or self.headers.get('X-Local-Token')!=TOKEN:return self.reply(403,{'error':'Local authorization required.'})
  origin=self.headers.get('Origin')
  if origin and origin not in (f'http://127.0.0.1:{PORT}',f'http://localhost:{PORT}'):return self.reply(403,{'error':'Local access only.'})
  if self.path=='/api/cancel':
   state={'status':'cancelled','message':'Cancelled. Temporary reference audio is being removed.'}
   if process:process.terminate()
   return self.reply(200,state)
  if self.path!='/api/generate':return self.reply(404,{})
  try:
   length=int(self.headers.get('Content-Length',0))
   if not 0<length<28_000_000:raise ValueError('Choose a recording smaller than 20 MB.')
   data=json.loads(self.rfile.read(length));mode=data.get('mode')
   if mode not in ('clone','preset'):raise ValueError('Choose a voice mode.')
   text=data.get('text','').strip()
   if not 1<=len(text)<=2500:raise ValueError('Enter between 1 and 2,500 characters.')
   pace=float(data.get('pace',1))
   if not .75<=pace<=1.25:raise ValueError('Pace must be between 0.75 and 1.25.')
   if data.get('voice') not in ('Ryan','Aiden'):raise ValueError('Choose Ryan or Aiden.')
   ref=None;transcript=data.get('reference_text','').strip()
   if mode=='clone':
    if not 1<=len(transcript)<=2000:raise ValueError('Type exactly what is said in the reference recording.')
    ref=base64.b64decode(data.get('reference',''),validate=True)
    if not 100<len(ref)<=20_000_000:raise ValueError('Choose a recording smaller than 20 MB.')
   if not lock.acquire(False):return self.reply(409,{'error':'A narration is already being generated.'})
   job=ROOT/'jobs'/uuid.uuid4().hex
   try:
    job.mkdir(mode=0o700)
    config={'text':text,'mode':mode,'pace':pace,'voice':data['voice'],'reference_text':transcript}
    (job/'request.json').write_text(json.dumps(config))
    if ref:(job/'reference').write_bytes(ref)
    state={'status':'running','id':job.name,'message':'Starting the local voice engine…'}
    threading.Thread(target=run_job,args=(job,),daemon=True).start()
   except Exception:shutil.rmtree(job,ignore_errors=True);lock.release();raise
   self.reply(202,state)
  except Exception as e:self.reply(400,{'error':str(e)})

if __name__=='__main__':
 try:server=ThreadingHTTPServer(('127.0.0.1',PORT),Handler)
 except OSError:print('Port 8765 is in use. Close the earlier Voice Studio window and try again.');sys.exit(1)
 for p in (ROOT/'jobs').iterdir():
  if p.is_dir():shutil.rmtree(p)
 print(f'Local Voice Studio: http://127.0.0.1:{PORT}',flush=True)
 if '--open' in sys.argv:webbrowser.open(f'http://127.0.0.1:{PORT}')
 try:server.serve_forever()
 except KeyboardInterrupt:pass
 finally:
  if process:process.terminate();process.wait()
  server.server_close()
  for p in (ROOT/'jobs').iterdir():
   if p.is_dir():shutil.rmtree(p,ignore_errors=True)
