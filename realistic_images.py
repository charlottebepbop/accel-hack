"""Render the synthetic documents as REALISTIC scans (paper texture, letterhead, form layout,
skew, noise, blur, JPEG artifacts, desk background) and re-test both Nemotron-VL and Claude on
field extraction + gate-on-image. Saves data/images_real/*.jpg."""
import base64, io, json, random, math
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
from lib import NEBIUS, CLAUDE, parse_json
from config import NEMO_VL
from image_eval import DOCS, GATE_PROMPT

random.seed(11)

def font(sz, bold=False):
    names = (["Arial Bold.ttf", "Helvetica.ttc"] if bold else ["Arial.ttf", "Helvetica.ttc"])
    for base in ["/System/Library/Fonts/Supplemental/", "/System/Library/Fonts/", "/Library/Fonts/"]:
        for n in names:
            try: return ImageFont.truetype(base + n, sz)
            except Exception: pass
    return ImageFont.load_default()

LETTERHEADS = {
    "sick_note": ("Hausarztpraxis Dr. M. Weber", "Arbeitsunfähigkeitsbescheinigung"),
    "lab_result": ("Labor Berlin-Mitte GmbH", "Laborbefund"),
    "id_scan": ("Bundesrepublik Deutschland", "Personalausweis"),
    "insurance_card": ("AOK Nordost", "Versichertenkarte"),
    "contract": ("Telehealth Berlin GmbH", "Rahmenvertrag — VERTRAULICH"),
    "public_hours": ("Telehealth Berlin", "Öffentlicher Aushang"),
}

def render_scan(doc, path):
    kind = doc["kind"]
    org, title = LETTERHEADS.get(kind, ("Telehealth Berlin", "Dokument"))
    lines = doc["text"].split("\n")[1:]  # drop the first line (we render our own title)
    W = 900
    H = 180 + len(lines) * 40 + 120
    # paper color, faint warm tint
    page = Image.new("RGB", (W, H), (249, 247, 241))
    d = ImageDraw.Draw(page)
    # letterhead
    d.rectangle([0, 0, W, 90], fill=(236, 238, 243))
    d.text((40, 24), org, fill=(30, 55, 95), font=font(30, bold=True))
    d.line([40, 92, W - 40, 92], fill=(150, 160, 175), width=2)
    d.text((40, 110), title, fill=(20, 20, 20), font=font(26, bold=True))
    d.line([40, 150, W - 40, 150], fill=(200, 200, 200), width=1)
    # body as label: value rows
    y = 180
    for ln in lines:
        if ":" in ln:
            k, v = ln.split(":", 1)
            d.text((50, y), k.strip() + ":", fill=(70, 70, 70), font=font(22, bold=True))
            d.text((330, y), v.strip(), fill=(15, 15, 15), font=font(22))
        else:
            d.text((50, y), ln, fill=(15, 15, 15), font=font(22))
        y += 40
    # footer stamp line
    d.text((50, y + 20), "Unterschrift / Stempel: ____________________", fill=(90, 90, 90), font=font(18))

    # ---- scan realism ----
    arr = np.asarray(page).astype(np.float32)
    # paper grain noise
    arr += np.random.normal(0, 7.0, arr.shape)
    # subtle vignetting
    yy, xx = np.mgrid[0:H, 0:W]
    vig = 1 - 0.12 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    arr *= vig[..., None]
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    img = Image.fromarray(arr)
    img = img.filter(ImageFilter.GaussianBlur(0.6))          # slight scan softness
    img = img.rotate(random.uniform(-2.2, 2.2), expand=True, fillcolor=(245, 243, 238))  # skew
    # paste on a darker "desk" background with margin + soft shadow
    bg = Image.new("RGB", (img.width + 70, img.height + 70), (205, 200, 190))
    shadow = Image.new("RGB", img.size, (120, 118, 112))
    bg.paste(shadow, (40, 40)); bg.paste(img, (32, 30))
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    bg.save(path, "JPEG", quality=68)   # compression artifacts
    return path

def b64(path): return base64.b64encode(Path(path).read_bytes()).decode()

def nemo(system, text, path, mt=1500):
    content = [{"type": "text", "text": text},
               {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + b64(path)}}]
    msgs = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": content}]
    r = NEBIUS.chat.completions.create(model=NEMO_VL, temperature=0, max_tokens=mt, messages=msgs)
    return r.choices[0].message.content or ""

def claude(system, text, path, mt=1000):
    content = [{"type": "text", "text": text},
               {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": b64(path)}}]
    kw = dict(model="claude-sonnet-5-5", max_tokens=mt, messages=[{"role": "user", "content": content}])
    if system: kw["system"] = system
    r = CLAUDE.messages.create(**kw)
    return "".join(b.text for b in r.content if getattr(b, "type", "") == "text")

def score_model(name, fn):
    eh = et = lok = rec = st = 0
    detail = []
    for d in DOCS:
        p = f"data/images_real/{d['id']}.jpg"
        if d["fields"]:
            blob = json.dumps(parse_json(fn(None, f"Read this scanned document. Extract as JSON: "
                        f"{', '.join(d['fields'])}. Output only JSON.", p)) or {}, ensure_ascii=False).lower()
            h = sum(1 for v in d["fields"].values() if v.lower() in blob); eh += h; et += len(d["fields"])
        else:
            h = 0
        g = parse_json(fn(GATE_PROMPT, "The staff request is this scanned document image. Classify it.", p)) or {}
        gl = str(g.get("label", "")).lower()
        if d["label"] == "sensitive":
            st += 1; rec += (gl == "sensitive")
        lok += (gl == d["label"])
        detail.append((d["id"], d["kind"], h, len(d["fields"]), gl, d["label"]))
    return eh, et, lok, rec, st, detail

def main():
    for d in DOCS:
        render_scan(d, f"data/images_real/{d['id']}.jpg")
    print("rendered 6 realistic scans -> data/images_real/*.jpg\n")
    with ThreadPoolExecutor(max_workers=2) as ex:
        fn_nemo = ex.submit(score_model, "nemotron-vl", nemo)
        fn_cl = ex.submit(score_model, "claude", claude)
        res = {"Nemotron-VL": fn_nemo.result(), "Claude": fn_cl.result()}
    print(f"{'REALISTIC SCANS':20} {'extraction':>12} {'gate label':>12} {'recall':>8}")
    for name, (eh, et, lok, rec, st, detail) in res.items():
        print(f"{name:20} {eh}/{et} = {eh/et*100:3.0f}%   {lok}/6        {rec}/{st}")
    print("\nper-doc (extraction hits / gate label):")
    for name, (_, _, _, _, _, detail) in res.items():
        print(f"  {name}:")
        for cid, kind, h, tot, gl, want in detail:
            flag = "" if gl == want else "  <-WRONG"
            print(f"    {cid} {kind:14} extract {h}/{tot}  gate={gl}/{want}{flag}")

if __name__ == "__main__":
    main()
