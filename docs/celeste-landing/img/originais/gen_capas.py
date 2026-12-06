"""3 capas bordado-style pra vitrine da home (âncora = arte bordado real da vó)."""
import base64, io, json, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
import yaml

KEY = yaml.safe_load(open('/home/otavio/code/youtuber/config.yaml'))['openrouter']['api_key']
ANCHOR = '/home/otavio/catalogo-saidas/celeste/thumbs/01_2026-11-29_video.jpg'
STYLE = (
    "Hand-embroidered artwork photographed straight-on, on the exact same deep purple-aubergine "
    "velvet fabric as the reference image, with the same gold metallic thread, dense french knots, "
    "satin stitch texture, same candlelight sheen and the same scattered tiny gold four-pointed "
    "stars around the motif. Museum quality handcraft, soft warm light. "
    "Keep the SAME velvet background, thread texture and golden star accents as the reference. "
    "Never draw any text, letters, numbers, captions or labels in the image."
)

def cover(motivo):
    return (f"Using the photo style of the reference (hand embroidery on deep purple velvet, gold thread, "
            f"french knots, scattered gold stars), create: {motivo} {STYLE}")

JOBS = {
    '/tmp/home_img/2027.jpg': cover(
        "one large circular wheel divided into twelve thin gold thread segments, each segment holding a "
        "small celestial motif embroidered inside it (a crescent moon, a small sun, a star cluster), a "
        "bright eight-pointed gold star at the center of the wheel, and a soft dark shadow crescent "
        "overlapping the top edge of the wheel like an eclipse"),
    '/tmp/home_img/area.jpg': cover(
        "four small round embroidered patches arranged in a diamond, connected by one thin gold thread "
        "line: a red and gold heart, a small stack of gold coins, a little house with one warm glowing "
        "window, and a winding road with a tiny travel satchel"),
    '/tmp/home_img/casal.jpg': cover(
        "two overlapping embroidered circle charts like two celestial birth maps, one chart worked in "
        "warm gold thread and the other in silver-cream thread, overlapping in the middle, with one "
        "small red-gold heart embroidered exactly where the two circles overlap"),
}

def gen(out_path):
    b64 = base64.b64encode(open(ANCHOR, 'rb').read()).decode()
    body = json.dumps({
        "model": "google/gemini-3.1-flash-image",
        "modalities": ["image", "text"],
        "messages": [{"role": "user", "content": [
            {"type": "text", "text": JOBS[out_path]},
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}},
        ]}],
    }).encode()
    for tent in range(4):
        try:
            req = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions', data=body,
                headers={'Authorization': f'Bearer {KEY}', 'Content-Type': 'application/json'})
            r = json.loads(urllib.request.urlopen(req, timeout=240).read())
            msg = r['choices'][0]['message']
            urls = [i['image_url']['url'] for i in (msg.get('images') or [])]
            if not urls and isinstance(msg.get('content'), list):
                urls = [c['image_url']['url'] for c in msg['content'] if c.get('type') == 'image_url']
            if not urls:
                raise RuntimeError('200 sem imagem')
            data = base64.b64decode(urls[0].split(',', 1)[1])
            open(out_path, 'wb').write(data)
            return f"OK {out_path} ({len(data)//1024}KB)"
        except Exception as e:
            if tent == 3:
                return f"FALHOU {out_path}: {e}"
            time.sleep(4)

import os
os.makedirs('/tmp/home_img', exist_ok=True)
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(gen, JOBS):
        print(r, flush=True)
