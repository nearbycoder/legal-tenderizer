"""Records the trailer voices with ElevenLabs, several takes of every line.

  ELEVENLABS_API_KEY=... python3 art/trailer/voice.py          all lines
  ELEVENLABS_API_KEY=... python3 art/trailer/voice.py 05 12    some of them, again

Takes go to build/trailer/takes. judge.py listens to them."""
import base64, json, os, sys, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'build', 'trailer', 'takes')
NARRATOR, NICKEL, GUS, SHERIFF = '2cW6cjkWenOhW7QrnJbJ', 'N2lVS1w4EtoT3dr4eOWO', 'nPczCjzI2devNBz1zQrb', 'pqHfZKP75CvOlQylNhV4'
LINES = {
    '01': (NARRATOR, '[epic movie trailer voice] [hushed, awestruck] Behind these walls... lie ONE BILLION bundles of cash.'),
    '02': (NARRATOR, '[epic movie trailer voice] [thrilled, building] And tonight... TWO criminal masterminds... are taking ALL of it!'),
    '03': (NARRATOR, '[epic movie trailer voice] [suddenly deflated, comic timing] There is just... one... tiny... problem.'),
    '04': (NICKEL, '[sheepish] So, uh. Every single bill is numbered. We can\'t spend ANY of it.'),
    '05': (NARRATOR, '[mischievous, low, rising with excitement] So they\'re not going to SPEND it...'),
    '06': (NARRATOR, '[epic movie trailer voice] [shouting with explosive excitement] They\'re going to SHRED IT!'),
    '07': (GUS, '[ravenous, gleeful, booming] GUS! IS! HUNGRY!'),
    '08': (NARRATOR, '[shouting with explosive excitement] GRAB IT! SCOOP IT! SUCK IT UP! THROW IT!'),
    '09': (NARRATOR, '[exhilarated] [laughs] Or train a flock of ROBOT BIRDS to steal it FOR you!'),
    '10': (NARRATOR, '[exhilarated, incredulous] This stopped being a robbery a LONG time ago!'),
    '11': (NARRATOR, '[hushed, mysterious] But the deeper they dig...'),
    '12': (NARRATOR, '[hushed, tense, building] ...the STRANGER the money gets.'),
    '13': (NICKEL, '[whispers, nervous excitement] I have no idea what\'s behind that door. [giggles] Probably more money!'),
    '14': (NARRATOR, '[heroic, building to a shout] This year... crime doesn\'t PAY!'),
    '15': (NARRATOR, '[epic movie trailer voice] [roaring, triumphant] It SHREDS!'),
    '16': (NARRATOR, '[booming, triumphant, huge title reveal] LEGAL... TENDERIZER!'),
    '17': (NARRATOR, '[excited, joyful, inviting] Free for EVERYONE! Play it in your browser... NOW!'),
    '18': (SHERIFF, '[stern, tired] Do not smile. [pause] [baffled] Why are you smiling?'),
}


def take(job):
    k, stability, seed = job
    voice, text = LINES[k]
    body = dict(text=text, model_id='eleven_v3', voice_settings=dict(stability=stability, similarity_boost=.75), seed=seed)
    q = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128', json.dumps(body).encode(),
                               {'xi-api-key': os.environ['ELEVENLABS_API_KEY'], 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(q, timeout=300) as r: j = json.load(r)
    except urllib.error.HTTPError as e:
        return f'{k}: {e.code} {e.read()[:200]}'
    open(f'{OUT}/{k}_{int(stability * 10)}_{seed}.mp3', 'wb').write(base64.b64decode(j['audio_base64']))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    first = int(os.environ.get('SEED', 1))
    jobs = [(k, s, first + i) for k in sys.argv[1:] or LINES for i, s in enumerate((0.0, 0.0, 0.5, 0.5))]
    with ThreadPoolExecutor(4) as e:
        for r in e.map(take, jobs):
            if r: print(r)
    print(len(os.listdir(OUT)), 'takes')
