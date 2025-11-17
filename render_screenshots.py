from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# Render text output files (select_*.txt) into PNG screenshots
BASE = Path('.')
OUT_DIR = BASE / 'outputs' / 'screenshots'
OUT_DIR.mkdir(parents=True, exist_ok=True)

files = sorted((BASE / 'outputs').glob('select_*.txt'))
if not files:
    print('No select_*.txt files found in outputs/.')
    raise SystemExit(1)

font = ImageFont.load_default()

for f in files:
    text = f.read_text(encoding='utf-8')
    lines = text.splitlines()
    if not lines:
        lines = ['']
    maxlen = max(len(line) for line in lines)
    # approximate character size
    # compute character size using getbbox for FreeTypeFont compatibility
    bbox = font.getbbox('A')
    cw = bbox[2] - bbox[0]
    ch = bbox[3] - bbox[1]
    padding = 10
    width = cw * (maxlen + 2) + padding * 2
    height = ch * (len(lines) + 2) + padding * 2
    image = Image.new('RGB', (max(200, width), max(50, height)), 'white')
    draw = ImageDraw.Draw(image)
    draw.multiline_text((padding, padding), text, font=font, fill='black')
    out_path = OUT_DIR / (f.stem + '.png')
    image.save(out_path)
    print(f'Wrote {out_path} ({width}x{height})')

print('Done. Generated screenshots in', OUT_DIR)
