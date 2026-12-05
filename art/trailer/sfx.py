"""Records the trailer's impacts, whooshes and machinery with ElevenLabs. The game's own sounds come from the game.

  ELEVENLABS_API_KEY=... python3 art/trailer/sfx.py           all
  ELEVENLABS_API_KEY=... python3 art/trailer/sfx.py boom hit  some of them, again"""
import json, os, sys, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'build', 'trailer', 'sfx')
SOUNDS = {
    'boom': ('huge deep cinematic movie trailer impact boom, sub bass drop, long rumbling tail', 4.5),
    'hit': ('single tight punchy cinematic trailer hit, big drum layered with metal, short', 1.6),
    'braam': ('epic cinematic trailer braam, low brass and distorted synth, menacing, one note', 4),
    'whoosh': ('fast airy cinematic whoosh transition passing by', 1.2),
    'whoosh2': ('big heavy cinematic whoosh building into a slam', 2),
    'riser': ('tense cinematic trailer riser, building tension, ending suddenly', 4),
    'counting': ('fast money counting machine flicking through banknotes, speeding up, then a ding', 2.5),
    'stamp': ('heavy metal ink stamp slammed onto a wooden desk once', 1),
    'start': ('giant industrial shredder starting up, motor revving up, heavy steel teeth spinning faster', 4),
    'shred': ('giant industrial shredder devouring huge stacks of paper, roaring motor, ripping and crunching', 5),
    'birds': ('squadron of small propeller drones flying past close, with cheeky magpie bird chatter', 4),
    'rain': ('thousands of paper money bundles pouring down like a waterfall, heavy rustling thuds', 4),
    'coins': ('jackpot, a treasure chest bursting open with gold coins spilling and a bright shimmer', 2.5),
    'door': ('enormous old bank vault door, heavy bolts and gears turning, clunk, then slowly grinding open', 6),
    'light': ('heavenly shimmering swell of light, airy choir pad rising to a peak', 4),
    'cave': ('deep quiet underground bank vault ambience, low ominous drone, distant metal creak', 8),
    'flash': ('old press camera flash bulb pop with shutter click, once', 1.2),
    'rustle': ('paws quickly grabbing bundles of paper money, rustling', 1.6),
    'thrown': ('heavy sack of paper thrown through the air, whoosh, then a gulp and a big metallic crunch', 2.5),
}


def record(name):
    text, seconds = SOUNDS[name]
    body = dict(text=text, duration_seconds=seconds, prompt_influence=.5, model_id='eleven_text_to_sound_v2')
    q = urllib.request.Request('https://api.elevenlabs.io/v1/sound-generation', json.dumps(body).encode(),
                               {'xi-api-key': os.environ['ELEVENLABS_API_KEY'], 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(q, timeout=300) as r: open(f'{OUT}/{name}.mp3', 'wb').write(r.read())
    except urllib.error.HTTPError as e:
        return f'{name}: {e.code} {e.read()[:200]}'


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    with ThreadPoolExecutor(4) as e:
        for r in e.map(record, sys.argv[1:] or SOUNDS):
            if r: print(r)
    print(len(os.listdir(OUT)), 'sounds')
