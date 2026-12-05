"""Cuts out the photos the game takes of its own hats and finds.

1. Run the built game with:  -batchmode -lt-pics <folder>
2. uv run --with pillow --with numpy art/ui/pics.py <folder>

Each item is photographed on white and on black, and the difference between the two gives a clean edge.
"""
import pathlib, sys
import numpy as np
from PIL import Image, ImageEnhance

SHOTS, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(__file__).parents[2] / 'game/Assets/Resources/Pics'
NAMES = {
    'Hat_Hat_FlatCap': 'hat_cap', 'Hat_Hat_TrafficCone': 'hat_cone', 'Hat_Hat_ChefHat': 'hat_chef', 'Hat_Hat_Propeller': 'hat_prop', 'Hat_Hat_HardHat': 'hat_hard',
    'Hat_Hat_Wizard': 'hat_wiz', 'Hat_Hat_TopHat': 'hat_top', 'Hat_Hat_Crown': 'hat_crown',
    'Relic_PocketWatch': 'find_watch', 'Relic_LuckyPenny': 'find_penny', 'Relic_Misprint': 'find_misprint', 'Relic_MoneyClip': 'find_clip', 'Relic_PaidStamp': 'find_stamp',
    'Relic_Piggy': 'find_pig', 'Relic_Diamond': 'find_gem', 'Relic_TopHat': 'find_hat', 'Relic_KeeperBook': 'find_ledger',
}
OUT.mkdir(parents=True, exist_ok=True)
for src, name in NAMES.items():
    w, b = (np.asarray(Image.open(SHOTS / f'{src}_{k}.png').convert('RGB'), np.float32) / 255 for k in 'wb')
    white, black = w[4, 4], b[4, 4]
    a = np.clip(1 - ((w - b) / np.maximum(white - black, .05)).mean(2), 0, 1)
    a = np.clip((a - .03) / .94, 0, 1)
    rgb = np.clip((b - black * (1 - a[..., None])) / np.maximum(a[..., None], .02), 0, 1)
    im = Image.fromarray((np.dstack([rgb, a]) * 255).astype(np.uint8), 'RGBA')
    im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 24 else 0).getbbox())
    rgb, a = ImageEnhance.Color(ImageEnhance.Brightness(im.convert('RGB')).enhance(1.22)).enhance(1.1), im.getchannel('A')
    im = Image.merge('RGBA', (*rgb.split(), a))
    side = int(max(im.size) * 1.04); sq = Image.new('RGBA', (side, side)); sq.paste(im, ((side - im.width) // 2, (side - im.height) // 2))
    sq.resize((256, 256), Image.LANCZOS).save(OUT / f'{name}.png')
print(len(NAMES), 'pictures')
