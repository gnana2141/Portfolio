"""Offline-only inference worker. Never connects to cloud services."""
import os,sys,json,wave,subprocess,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
for key in ['HF_HUB_OFFLINE','TRANSFORMERS_OFFLINE','HF_HUB_DISABLE_TELEMETRY','DO_NOT_TRACK']:
 os.environ[key]='1'
os.environ['HF_HOME']=str(ROOT/'.cache/huggingface')
os.environ['TOKENIZERS_PARALLELISM']='false'
os.environ['PATH']=str(ROOT/'bin')+os.pathsep+os.environ.get('PATH','')
def network_guard(event,args):
 if event in ('socket.connect','socket.getaddrinfo','socket.sendto'):
  raise RuntimeError('Network requests are disabled during voice generation.')
sys.addaudithook(network_guard)
def main():
 job=Path(sys.argv[1]);config=json.loads((job/'request.json').read_text())
 def progress(text): (job/'progress.txt').write_text(text)
 progress('Loading the local voice model…')
 import mlx.core as mx
 import numpy as np
 from mlx_audio.tts.utils import load_model
 model=load_model(str(ROOT/'models'/config['mode']))
 kwargs={}
 if config['mode']=='clone':
  progress('Preparing your reference recording locally…')
  subprocess.run([str(ROOT/'bin/ffmpeg'),'-nostdin','-y','-v','error','-protocol_whitelist','file,pipe','-i',str(job/'reference'),'-t','30','-ac','1','-ar','24000',str(job/'reference.wav')],check=True,timeout=60)
  kwargs={'ref_audio':str(job/'reference.wav'),'ref_text':config['reference_text']}
 chunks=re.split(r'(?<=[.!?])\s+',config['text'].strip());audios=[];sr=24000
 for i,chunk in enumerate(chunks):
  if not chunk.strip():continue
  progress(f'Generating sentence {i+1} of {len(chunks)} on your Mac…')
  if config['mode']=='clone':
   results=model.generate(text=chunk,lang_code='English',max_tokens=1200,temperature=.7,**kwargs)
  else:
   results=model.generate_custom_voice(text=chunk,speaker=config['voice'],language='English',max_tokens=1200,temperature=.7)
  for result in results:
   mx.eval(result.audio);audios.append(np.asarray(result.audio,dtype=np.float32).reshape(-1));sr=result.sample_rate
  audios.append(np.zeros(int(sr*.2),dtype=np.float32))
 if not audios:raise RuntimeError('The model returned no audio. Try a shorter sentence.')
 audio=np.concatenate(audios);audio=np.clip(audio,-1,1)
 with wave.open(str(job/'raw.wav'),'wb') as wav:
  wav.setnchannels(1);wav.setsampwidth(2);wav.setframerate(sr);wav.writeframes((audio*32767).astype('<i2').tobytes())
 output=ROOT/'audio-output'/f"{job.name}.wav"
 subprocess.run([str(ROOT/'bin/ffmpeg'),'-nostdin','-y','-v','error','-i',str(job/'raw.wav'),'-af',f"atempo={config['pace']}",str(output)],check=True,timeout=90)
 progress('Finished. Your audio is saved on this Mac.')
 print(json.dumps({'output':output.name}),flush=True)
if __name__=='__main__':
 try:main()
 except Exception as e:
  message=str(e)
  if 'Metal device' in message:message='The voice engine cannot access the Mac graphics processor in this session. Open Start Voice Studio.command directly on your Mac and try again.'
  print(json.dumps({'error':message}),file=sys.stderr);sys.exit(1)
