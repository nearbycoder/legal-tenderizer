# /// script
# dependencies = ["numpy"]
# ///
"""Measures how loud the characters' trailer lines are, 60 times a second, so their mouths can follow while filming.
Run it with uv, before filming."""
import os, subprocess
import numpy as np

T = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'build', 'trailer')
os.makedirs(f'{T}/lips', exist_ok=True)
for take in ('04_5_4', '07_0_2', '13_0_1'):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{T}/takes/{take}.mp3', '-ar', '24000', '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32)
    level = np.array([np.sqrt((a[max(0, i - 400):i + 600] ** 2).mean()) for i in range(0, len(a), 400)])
    level = np.clip(level / np.percentile(level, 92), 0, 1.1) ** .8
    open(f'{T}/lips/{take[:2]}.txt', 'w').write(' '.join(f'{x:.3f}' for x in level))
    print(take, len(level) / 60)
