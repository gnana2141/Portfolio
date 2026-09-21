# Local Voice Studio

A private voice workspace for this Apple Silicon Mac. Double-click **Start Voice Studio.command** to open the app. Keep the Terminal window open while using it; press Control-C there to stop.

## Using your voice
1. Choose **My voice**.
2. Select a clear 5–20-second WAV, MP3, or M4A recording of yourself. It is sent only to the app running on 127.0.0.1 on this Mac, never to a cloud service.
3. Type exactly what you say in that recording.
4. Enter the new narration, choose a pace, and generate. Begin with one sentence to check pronunciation and similarity.
5. Preview the result and download its WAV file.

## First-time setup from GitHub
Requires an Apple Silicon Mac, Python 3.11, and FFmpeg. In this directory:

```sh
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements-lock.txt
mkdir -p bin
ln -s "$(command -v ffmpeg)" bin/ffmpeg
.venv/bin/python download_models.py
```

Install FFmpeg before creating the link (for example, `brew install ffmpeg` if you use Homebrew). Models and executable binaries are not included in GitHub. The model download is several GB and needs internet; voice generation runs locally after setup.

Then double-click **Start Voice Studio.command**, or run `.venv/bin/python server.py --open`. Use **Finish Model Setup.command** to resume incomplete model downloads.

## Privacy
The setup script downloads software and models from public package/model repositories. The running application uses local models, disables Hugging Face telemetry and online access, and blocks outbound Python socket connections in its generation worker. The interface contains no external fonts, scripts, analytics, or cloud endpoints. It listens only on 127.0.0.1, not the local network. No cloud voice API is used.

Selected reference audio is kept temporarily in a private job directory and deleted after generation, cancellation, or failure. Generated WAV files remain in `audio-output` until you remove them. No automatic portfolio publishing happens. Your computer's own backups or folder-sync settings are separate from this app.

## Models
Qwen3-TTS 0.6B Base and CustomVoice, in MLX 8-bit format. Model license: Apache 2.0. Runtime: MLX Audio. Downloads are stored in `models`. Initial downloads use several GB of disk space. Generation speed and voice similarity vary with recording quality and hardware.

Sources:
- https://github.com/QwenLM/Qwen3-TTS
- https://github.com/Blaizzy/mlx-audio
- https://huggingface.co/mlx-community/Qwen3-TTS-12Hz-0.6B-Base-8bit
- https://huggingface.co/mlx-community/Qwen3-TTS-12Hz-0.6B-CustomVoice-8bit

## Validation status
The interface, request validation, loopback-only access, outbound Python-network blocking, and temporary-file cleanup were checked. End-to-end voice generation could not be verified inside the Codex session because the Metal graphics device is unavailable there. Launch directly on your Mac to test the voice engine. If the same message persists, the engine needs an alternative runtime; it must not be treated as a successful setup.
