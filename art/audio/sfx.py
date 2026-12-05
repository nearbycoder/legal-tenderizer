"""Records the game's sound effects with ElevenLabs.

  ELEVENLABS_API_KEY=... uv run --with numpy --with librosa --with soundfile --with scipy python art/audio/sfx.py            whatever is missing
  ELEVENLABS_API_KEY=... uv run --with numpy --with librosa --with soundfile --with scipy python art/audio/sfx.py slam siren  new takes of these

Each sound is: what to ask for, seconds to ask for, longest it may be in the game, loudness in dB, how many variations."""
import glob, json, os, sys, tempfile, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
import librosa, numpy as np, soundfile as sf

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'game', 'Assets', 'Resources', 'Audio')
SR = 44100
GAME = ', polished cartoon video game sound effect, clean, close, no music, no voice'
JINGLE = ', short polished video game jingle, warm brass and vibes, heist caper mood'
LOOPS = ('vacuum', 'drone', 'grind', 'jet', 'amb')

SOUNDS = {
    # hands and tools
    'grab': ('one quick snatch of a crisp stack of banknotes, papery flick', .6, .22, -17, 4),
    'scoop': ('metal pail scoops once through a heap of paper money, papery crunch with a light tin ring', .8, .42, -16, 4),
    'dig': ('shovel digs once into a deep heap of paper money, crisp crunch and scoop', .9, .55, -15, 4),
    'swing': ('shovel swung fast through the air, one short airy whoosh', .6, .32, -20, 3),
    'hug': ('arms scoop up a huge armful of paper money, big soft papery rustle and squeeze', 1.2, .9, -15, 1),
    'slam': ('giant shovel slams into the ground, huge deep impact, paper money erupts and flutters down', 2.5, 2.2, -11, 1),
    'overload': ('vacuum machine overloads into a tiny black hole, rising whine then a deep sucking boom', 2, 1.8, -12, 1),
    'steam': ('hot machine vents a burst of steam, hiss fading out', 1.3, 1.2, -18, 1),
    'swap': ('tool pulled from a canvas bag, quick cloth and metal handling click', .6, .28, -22, 1),
    'ready': ('small bright metallic ping meaning ability ready, soft', .7, .5, -22, 1),
    'whistle': ('loud two-finger whistle calling birds back, cheerful and quick', 1.3, 1.2, -16, 1),
    'whoosh': ('soft fast whoosh of something thrown through the air', .7, .5, -19, 1),
    # moving
    'jump': ('short soft cloth and breath of a light cartoon character jumping', .5, .24, -24, 1),
    'land': ('soft shoes land on polished marble, single light thud', .5, .26, -21, 1),
    'land_paper': ('character drops into a deep pile of paper money, soft crunchy landing', .7, .5, -18, 1),
    'step': ('single soft shoe footstep on polished marble in a large hall', .5, .20, -26, 4),
    'step_paper': ('single footstep into loose paper money, light crunchy rustle', .5, .26, -24, 4),
    # Gus
    'shred': ('paper shredder teeth rip through one bundle of banknotes, quick crunchy zip', .6, .34, -17, 4),
    'chomp': ('giant friendly machine takes one enormous bite, metal teeth clang shut with a huge paper crunch', 1.4, 1.2, -12, 1),
    'gulp': ('big cartoon gulp, round and wet', .6, .4, -18, 1),
    'purr': ('big friendly machine purrs like a happy cat, low rattling motor, cosy', 1.8, 1.7, -18, 1),
    'clunk': ('heavy bank vault lock turns, big satisfying mechanical clunk', 1.4, 1.3, -14, 1),
    'pump': ('brass hydraulic pump, one squelchy push and a hiss', 1.1, 1.0, -19, 1),
    'express': ('pneumatic tube sucks a person away, quick vacuum thoomp and rattle', 1.4, 1.2, -14, 1),
    # money
    'cash': ('tiny bright cash register ching with two coins', .6, .40, -22, 3),
    'buy': ('cheerful cash register opens, ka-ching and a pleasing coin sparkle', 1.2, 1.1, -17, 1),
    'crit': ('bright metallic ding with a quick sparkle, satisfying bonus hit', .7, .5, -19, 1),
    'lucky': ('lucky clover sparkle, four rising glittery chimes', 1.5, 1.4, -19, 1),
    'jackpot': ('slot machine jackpot, bells ringing and a torrent of coins pouring out', 3.2, 3.0, -14, 1),
    'pour': ('avalanche of paper money and coins pours from a ceiling hatch into a huge vault, rumbling, long', 6, 5.6, -14, 1),
    'teller': ('old brass ticket machine whirs, stamps paper and dings', 1.6, 1.5, -18, 1),
    'note': ('magical golden banknote found, soft paper flourish and warm shimmering bell', 2, 1.8, -18, 1),
    'relic': ('rare treasure discovered, wondrous rising harp and glowing choir shimmer', 3.2, 3.0, -16, 1),
    'chest': ('old wooden treasure chest creaks open and coins spill out', 1.8, 1.6, -16, 1),
    'bill_spawn': ('magic paper banknote appears in the air, fluttering wings and a gentle sparkle', 1.5, 1.3, -22, 1),
    'boost': ('power-up grabbed, quick energetic whoosh rising into a bright zing', 1.3, 1.2, -16, 1),
    # menus
    'click': ('crisp small brass button click', .5, .12, -21, 1),
    'hover': ('very soft tiny paper tick, interface hover', .5, .07, -30, 1),
    'open': ('leather ledger book opens with a quick page rustle', .6, .5, -21, 1),
    'close': ('leather ledger book closes, soft thump', .6, .4, -21, 1),
    'deny': ('two low dull wooden knocks meaning no, gentle', .6, .4, -20, 1),
    # little fanfares
    'learn': ('new skill learned, sneaky vibraphone flourish' + JINGLE, 1.8, 1.7, -17, 1),
    'level': ('level up, proud rising muted trumpets' + JINGLE, 1.8, 1.7, -16, 1),
    'achieve': ('achievement unlocked, cheeky brass stab and finger snaps' + JINGLE, 2.2, 2.1, -16, 1),
    'task': ('task complete, two happy rising notes' + JINGLE, 1.4, 1.3, -17, 1),
    'area': ('grand new area revealed, mysterious low brass swell and a gong shimmer' + JINGLE, 3.4, 3.3, -15, 1),
    'event': ('special event starts, excited brass fanfare with a cymbal' + JINGLE, 2, 1.9, -15, 1),
    # the bank
    'siren': ('old hand-cranked air raid siren, one slow long rise and one slow long fall, echoing in a huge vault', 4.2, 4.0, -17, 1),
    'drone_up': ('little mechanical bird powers on, chirp and propeller spin-up', 1.1, 1.0, -19, 1),
    'camera': ('old police flash camera, loud shutter clack and flash bulb pop', .8, .6, -14, 1),
    'gate': ('heavy jail cell door slides shut and slams, long metal echo', 2.6, 2.5, -13, 1),
    'creak': ('gigantic round vault door slowly swings open, deep groaning metal', 4.2, 4.0, -15, 1),
    'nickel': ('tiny raccoon chitter, one short cute cheeky chirp', .5, .22, -22, 4),
    # loops
    'vacuum': ('industrial vacuum cleaner already running at constant full speed, perfectly steady unchanging deep roar, no start, no stop', 4, 4, -19, 1),
    'grind': ('big industrial paper shredder grinding steadily, rhythmic crunching gears', 4, 4, -19, 1),
    'drone': ('several small clockwork bird propellers hovering, soft steady whirr', 4, 4, -24, 1),
    'jet': ('small jetpack thrust, steady rushing air with a warm rumble', 4, 4, -19, 1),
    'amb': ('room tone of an enormous quiet bank vault, distant ventilation, far-off paper rustling, calm', 14, 14, -34, 1),
}


def record(name, n):
    text, seconds, longest, db, _ = SOUNDS[name]
    loop = name in LOOPS
    body = dict(text=text + ('' if text.endswith(JINGLE) else GAME), duration_seconds=max(.5, seconds), prompt_influence=.5, model_id='eleven_text_to_sound_v2', loop=loop)
    q = urllib.request.Request('https://api.elevenlabs.io/v1/sound-generation', json.dumps(body).encode(),
                               {'xi-api-key': os.environ['ELEVENLABS_API_KEY'], 'Content-Type': 'application/json'})
    try:
        with tempfile.NamedTemporaryFile(suffix='.mp3') as f, urllib.request.urlopen(q, timeout=300) as r:
            f.write(r.read()); f.flush()
            y = librosa.load(f.name, sr=SR)[0]
    except urllib.error.HTTPError as e: return f'{name}: {e.code} {e.read()[:200]}'
    if not loop:
        env = np.abs(y); y = y[max(0, int(np.argmax(env > env.max() * .07)) - 120):][:int(longest * SR)]
        env = np.abs(y); y = y[:len(y) - int(np.argmax(env[::-1] > env.max() * .006))]
        k = min(len(y) // 3, int(SR * .25)); y[-k:] *= np.linspace(1, 0, k) ** 1.6
    w = int(SR * .05); loud = np.sqrt(np.convolve(y ** 2, np.ones(w) / w, 'same').max()) + 1e-9
    y *= min(10 ** ((db + 5) / 20) / loud, .93 / (np.abs(y).max() + 1e-9))
    f = f'{OUT}/{name}{"" if n == 0 else f"_{n}"}.wav'
    sf.write(f, y, SR, subtype='PCM_16')
    return f'{os.path.basename(f)} {len(y) / SR:.2f}s'


if __name__ == '__main__':
    jobs = []
    for name in sys.argv[1:] or SOUNDS:
        have = glob.glob(f'{OUT}/{name}.wav') + glob.glob(f'{OUT}/{name}_[0-9].wav')
        if have and not sys.argv[1:]: continue
        for f in have: os.remove(f)
        n = SOUNDS[name][4]
        jobs += [(name, i) for i in (range(1, n + 1) if n > 1 else [0])]
    with ThreadPoolExecutor(4) as e:
        for r in e.map(lambda j: record(*j), jobs): print(r, flush=True)
