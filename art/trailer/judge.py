"""Listens to recorded takes: what was said, how long it took, how much the pitch moves and how loud it is.

  uv run --python 3.12 --with librosa --with mlx-whisper python art/trailer/judge.py build/trailer/takes [05 12]"""
import glob, os, sys
import librosa, mlx_whisper, numpy as np

for f in sorted(glob.glob(sys.argv[1] + '/*.mp3')):
    if sys.argv[2:] and not os.path.basename(f).startswith(tuple(sys.argv[2:])): continue
    y, sr = librosa.load(f, sr=16000)
    y = librosa.effects.trim(y, top_db=34)[0]
    f0, voiced, _ = librosa.pyin(y, fmin=60, fmax=420, sr=sr); f0 = f0[voiced]
    notes = 12 * np.log2(f0 / np.median(f0)) if len(f0) else np.zeros(1)
    loud = 20 * np.log10(np.percentile(librosa.feature.rms(y=y)[0], 90) + 1e-6)
    text = mlx_whisper.transcribe(f, path_or_hf_repo='mlx-community/whisper-small.en-mlx')['text'].strip()
    print(f"{os.path.basename(f)[:-4]:9s} {len(y) / sr:5.2f}s  pitch moves {np.percentile(notes, 95) - np.percentile(notes, 5):4.1f}  loud {loud:5.1f}  {text}", flush=True)
