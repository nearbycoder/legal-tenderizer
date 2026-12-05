"""Records the trailer's music with ElevenLabs, one part per act.   ELEVENLABS_API_KEY=... python3 art/trailer/music.py 1 2"""
import json, os, sys, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'build', 'trailer', 'music')
STYLE = ['instrumental blockbuster movie trailer music', 'heist caper comedy', 'huge cinematic drums', 'funky big band brass', 'slap bass', 'punchy modern trailer mix', '120 bpm', 'D minor']
AVOID = ['vocals', 'lyrics', 'singing', 'spoken word', 'lo-fi', 'sad', 'dubstep', 'weak ending']
ACTS = [
    (13000, 'Sneaking In', 'quiet and mysterious, ticking clock, tiptoeing upright bass, low strings swell with wonder, drums and brass build to one huge chord', ['mysterious', 'slow build']),
    (12000, 'A Small Problem', 'the music stops dead, then comic pizzicato strings, a bumbling bassoon and finger snaps, very sparse, last two seconds a fast rising riser', ['comic', 'sparse', 'sneaky']),
    (25000, 'The Drop', 'explosive drop on the first beat, full big band brass riff, slap bass, giant drums, wah guitar, unstoppable and joyful, gets bigger and bigger', ['explosive', 'high energy', 'joyful']),
    (15000, 'Going Deeper', 'sudden hush, deep hand drums and an eerie low choir pad without words, glass marimba, tension, last three seconds an enormous riser', ['hushed', 'eerie', 'tense']),
    (19000, 'Grand Finale', 'massive drop on the first beat, the big band riff returns with full orchestra, trumpets screaming high, double time drums, one final gigantic hit at the end and then silence', ['epic', 'triumphant', 'maximum energy', 'hard stop ending']),
]


def record(seed):
    body = dict(model_id='music_v2_5', seed=seed, composition_plan=dict(chunks=[
        dict(text='[%s] {instrumental, %s}' % (n, t), duration_ms=ms, positive_styles=STYLE + s, negative_styles=AVOID) for ms, n, t, s in ACTS]))
    q = urllib.request.Request('https://api.elevenlabs.io/v1/music?output_format=mp3_48000_192', json.dumps(body).encode(),
                               {'xi-api-key': os.environ['ELEVENLABS_API_KEY'], 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(q, timeout=900) as r: data = r.read()
    except urllib.error.HTTPError as e:
        return f'{seed}: {e.code} {e.read()[:500]}'
    open(f'{OUT}/{seed}.mp3', 'wb').write(data)
    return f'{seed}: {len(data) // 1024} KB'


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    with ThreadPoolExecutor(2) as e:
        for r in e.map(record, map(int, sys.argv[1:] or ['1'])): print(r, flush=True)
