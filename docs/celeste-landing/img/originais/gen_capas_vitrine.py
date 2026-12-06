"""8 capas bordado-style novas pra vitrine da Celeste (mesma âncora do gen_capas.py)."""
import base64, io, json, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
import yaml

KEY = yaml.safe_load(open('/home/otavio/code/youtuber/config.yaml'))['openrouter']['api_key']
ANCHOR = '/home/otavio/catalogo-saidas/celeste/thumbs/01_2026-11-29_video.jpg'
OUT = '/home/otavio/code/brisar.feat-landing-vitrine/backend/app/features/site/static/assets'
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
    f'{OUT}/amizade.jpg': cover(
        "two small round embroidered chart-wheels side by side, one worked in warm gold thread and "
        "one in silver-cream thread, joined in the middle by a knotted gold friendship-thread braid, "
        "with one small gold star stitched exactly on the knot"),
    f'{OUT}/radio.jpg': cover(
        "an old-fashioned golden gramophone with a big curved horn, and three tiny golden stars "
        "floating out of the horn like little musical notes"),
    f'{OUT}/cafe.jpg': cover(
        "a small golden embroidered coffee cup on a little saucer, with two curling steam wisps that "
        "turn into tiny gold stars rising up"),
    f'{OUT}/horizonte.jpg': cover(
        "a half-sun rising over a horizontal gold thread horizon line, its rays climbing upward, "
        "with a dotted gold thread path leading from the horizon up to one bright eight-pointed star"),
    f'{OUT}/ceu-cheio.jpg': cover(
        "a wide embroidered night-sky panorama: a crescent moon, a small sun low on one side, many "
        "golden stars of different sizes and two shooting stars with stitched trailing tails"),
    f'{OUT}/sol.jpg': cover(
        "one large radiant golden sun with alternating straight and wavy embroidered rays around it, "
        "and small four-pointed stars stitched in the gaps between the rays"),
    f'{OUT}/orbitas.jpg': cover(
        "a small golden sun at the center with three dotted gold thread orbit ellipses crossing around "
        "it, each orbit carrying one embroidered planet (a ringed planet, a round one, a tiny crescent one)"),
    f'{OUT}/luneta.jpg': cover(
        "a brass embroidered telescope on a small tripod pointing up to the sky, with a trail of tiny "
        "gold stars leading from the lens to one bright large eight-pointed star"),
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
os.makedirs('/tmp/home_img_capas', exist_ok=True)
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(gen, JOBS):
        print(r, flush=True)
