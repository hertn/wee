"""Draws the pictures, makes the sounds and writes skin.json: uv run --no-project --with pillow --with resvg-py --with numpy python make.py"""
import json, io, wave, numpy as np, resvg_py
from PIL import Image, ImageDraw
def svg(w, h, body): return Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>')))).convert('RGBA')
def write(s): json.dump(s, open('skin.json', 'w'), indent=2)

# --- Wee: white grid, curved bar, two round buttons ---
X, Y, W, H, GX, GY = 116, 58, 404, 212, 24, 45   # (1080 - Y) / (H + GY) must stay under 4: the launcher then scrolls after three rows
def grid(back, slot, edge):
    cells = ''.join(f'<rect x="{X+c*(W+GX)}" y="{Y+r*(H+GY)}" width="{W}" height="{H}" rx="30" fill="{slot}" stroke="{edge}" stroke-width="5"/>' for r in range(3) for c in range(4))
    lines = ''.join(f'<rect y="{y}" width="1920" height="2" fill="{edge}" opacity=".22"/>' for y in range(0, 1080, 6))
    return svg(1920, 1080, f'<rect width="1920" height="1080" fill="{back}"/>{lines}{cells}').convert('RGB')
def bar(back, a, b, line, ring):   # solid down to the clock, so a fourth row of apps stays hidden until it is scrolled to
    p = 'M0 826H270C430 826 440 934 640 934H1280C1480 934 1490 826 1650 826H1920'
    holes = ''.join(f'M{x-82} 958a82 82 0 1 0 164 0a82 82 0 1 0 -164 0z' for x in (150, 1770))   # the apps' own buttons show through
    rings = ''.join(f'<circle cx="{x}" cy="958" r="86" fill="none" stroke="{ring}" stroke-width="7"/>' for x in (150, 1770))
    im = svg(1920, 1080, f'<defs><linearGradient id="g" x1="0" y1="826" x2="0" y2="1080" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient></defs><path fill-rule="evenodd" d="{p}V1080H0z{holes}" fill="url(#g)"/><path d="{p}" fill="none" stroke="{line}" stroke-width="7"/>{rings}')
    full = Image.open(back).convert('RGBA'); full.alpha_composite(im); hole = im.getchannel('A').point(lambda v: 255); d = ImageDraw.Draw(hole)
    for x in (150, 1770): d.ellipse((x - 81, 877, x + 81, 1039), fill=0)
    full.putalpha(hole); return full.crop((0, 806, 1920, 1080))
grid('#f1f3f4', '#e3e6e8', '#c3c9cd').save('back.png'); grid('#17191b', '#222528', '#3b4146').save('back-dark.png')
bar('back.png', '#dfe4e7', '#bcc4c9', '#34beed', '#34beed').save('bar.png'); bar('back-dark.png', '#2b3034', '#15181a', '#34beed', '#34beed').save('bar-dark.png')
svg(W + 10, H + 10, f'<path fill-rule="evenodd" fill="none"/><rect x="5" y="5" width="{W}" height="{H}" rx="30" fill="none" stroke="#aab3b9" stroke-width="5"/>').save('edge.png')
def wee(back, bar, ink, soft, knob, light, glow): return {
  'background': {'image': back},
  'decorations': [{'image': bar, 'x': 0, 'y': 806, 'width': 1920, 'front': True}, {'text': '{time}', 'x': 960, 'y': 844, 'size': 66, 'align': 'center', 'color': soft, 'font': 'digits.ttf', 'front': True}, {'text': '{date}', 'x': 960, 'y': 962, 'size': 50, 'align': 'center', 'color': ink, 'front': True}],
  'settingsButton': {'x': 66, 'y': 874, 'size': 168, 'gap': 1452, 'color': soft, 'background': knob, 'selected': {'background': glow},
    'buttons': [{'does': 'settings'}, {'does': 'light', 'image': light}]}}
w = wee('back.png', 'bar.png', '#5b656c', '#7b868d', '#f7f9fa', 'moon.png', '#a9e6fb'); k = wee('back-dark.png', 'bar-dark.png', '#d5dbdf', '#aeb8be', '#0f1113', 'sun.png', '#17708f')
write({'name': 'Wee', 'version': '1.1', 'font': 'round.ttf', 'effects': {'smooth': True}, 'animations': {'move': 'instant', 'selected': 'pulse', 'selectedSpeed': .8, 'open': 'zoom'}, **w,
  'apps': {'layout': 'grid', 'columns': 4, 'x': X, 'y': Y, 'width': W, 'shape': round(W / H, 4), 'gap': GX, 'rowGap': GY, 'corner': 30, 'overlay': {'image': 'edge.png', 'x': 5, 'y': 5},
           'selected': {'border': '#34beed', 'borderWidth': 9, 'borderGap': 3}, 'name': {'show': 'never'}},
  'menu': {'x': 700, 'y': 190, 'width': 1100, 'rowHeight': 80, 'size': 38, 'color': '#5b656c', 'corner': 30, 'background': '#f1f3f4', 'title': {'x': 120, 'y': 80, 'size': 58, 'color': '#5b656c'},
           'preview': {'x': 120, 'y': 330, 'width': 500, 'corner': 30, 'border': '#34beed', 'borderWidth': 6}, 'selected': {'color': '#14607c', 'background': '#ffffff', 'border': '#34beed', 'borderWidth': 5}},
  'options': {'x': 660, 'y': 280, 'width': 600, 'corner': 36, 'background': '#f7f9fa', 'border': '#34beed', 'borderWidth': 6},
  'dark': {**k, 'menu': {'color': '#d5dbdf', 'background': '#17191b', 'title': {'color': '#ffffff'}, 'selected': {'color': '#ffffff', 'background': '#2b3034'}}, 'options': {'background': '#222528'},
    'controlCenter': {'background': '#17191b', 'clock': {'color': '#aeb8be'}, 'date': {'color': '#d5dbdf'}, 'buttons': {'color': '#d5dbdf', 'valueColor': '#aeb8be', 'background': '#2b3034', 'selected': {'color': '#ffffff', 'background': '#17708f'}}}},
  'sounds': {'forward': 'forward.wav', 'back': 'back.wav', 'open': 'open.wav'},
  # the control center: a white card in the middle, with round buttons
  'controlCenter': {'x': 410, 'y': 70, 'width': 1100, 'corner': 44, 'background': '#f7f9fa', 'border': '#34beed', 'borderWidth': 6, 'dim': .4, 'open': 'fade',
    'clock': {'x': 494, 'y': 130, 'size': 96, 'color': '#7b868d', 'font': 'digits.ttf'}, 'date': {'x': 1426, 'y': 166, 'size': 40, 'align': 'right', 'color': '#5b656c'},
    'buttons': {'x': 460, 'y': 282, 'width': 490, 'height': 116, 'gap': 20, 'corner': 58, 'size': 31, 'valueSize': 26, 'color': '#5b656c', 'valueColor': '#7b868d', 'background': '#e3e8ea', 'iconSize': 44, 'iconX': 34, 'textX': 104,
      'selected': {'color': '#14607c', 'background': '#ffffff', 'border': '#34beed', 'borderWidth': 7}}},
  'credits': {'Creator': 'hertn', 'Icons and sounds': 'hertn', 'Font': 'Joe Prince', 'Clock font': 'keshikan'}})

# --- sounds, all made here ---
R = 44100
def save(f, s, peak=.9):
    s = s / np.abs(s).max() * peak; s[-60:] *= np.linspace(1, 0, 60)
    with wave.open(f, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((s * 32767).astype('<i2').tobytes())
def tone(f, long, fade, glide=1.): t = np.arange(int(R * long)) / R; return np.sin(2 * np.pi * f * (t + (glide - 1) * t * t / (2 * long))) * np.exp(-t / fade) * np.minimum(t / .0008, 1)
def after(*parts):   # (start in seconds, sound) laid over each other
    out = np.zeros(max(int(R * at) + len(x) for at, x in parts))
    for at, x in parts: k = int(R * at); out[k:k + len(x)] += x
    return out
def plink(f): return tone(f, .08, .020, 1.35) + .25 * tone(f * 3, .08, .008)   # a bubble that rises
save('forward.wav', plink(980), .75); save('back.wav', plink(780), .75)
save('open.wav', after((0, tone(659, .8, .12, 1.05)), (.07, tone(988, .8, .14)), (.14, tone(1319, .8, .28)), (.14, .3 * tone(2638, .8, .15))), .6)
