"""One-time model download. This script never reads user audio."""
import os
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.environ['HF_HOME']=str(ROOT/'.cache/huggingface')
os.environ['HF_HUB_DISABLE_TELEMETRY']='1'
os.environ['HF_HUB_DOWNLOAD_TIMEOUT']='120'
from huggingface_hub import snapshot_download
for mode,name in [('clone','Base'),('preset','CustomVoice')]:
 print('Downloading',mode,flush=True)
 snapshot_download('mlx-community/Qwen3-TTS-12Hz-0.6B-'+name+'-8bit',local_dir=ROOT/'models'/mode,max_workers=3)
 (ROOT/'models'/mode/'.ready').write_text('download-complete')
print('Both voice models are ready. You can now disconnect from the internet.',flush=True)
