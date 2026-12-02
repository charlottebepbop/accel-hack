"""Image moat eval for Nemotron-3.5-Super-VL. Renders synthetic telehealth documents to PNG and
tests two capabilities that the text-only open model (gpt-oss) structurally cannot do:
  (1) field extraction from a document IMAGE
  (2) the sensitivity GATE run on a document IMAGE (a scanned record is sensitive)
All documents are synthetic. Saves images to data/images/ and results to results/image_eval.jsonl."""
import base64, io, json, re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
from lib import NEBIUS, parse_json
from config import NEMO_VL

GATE_PROMPT = Path("inputs/prompt.txt").read_text()

def font(sz):
    for p in ["/System/Library/Fonts/Supplemental/Arial.ttf", "/Library/Fonts/Arial.ttf"]:
        try: return ImageFont.truetype(p, sz)
        except Exception: pass
    return ImageFont.load_default()

def render(text, path, w=780):
    lines = text.split("\n")
    h = 40 + len(lines) * 30
    img = Image.new("RGB", (w, h), "white")
    d = ImageDraw.Draw(img)
    d.multiline_text((24, 20), text, fill="black", font=font(20), spacing=10)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    img.save(path, "PNG")
    return path

def b64(path):
    return base64.b64encode(Path(path).read_bytes()).decode()

def vl(messages, max_tokens=1500):
    r = NEBIUS.chat.completions.create(model=NEMO_VL, temperature=0, max_tokens=max_tokens, messages=messages)
    return r.choices[0].message.content or "", r.usage.completion_tokens

# ---- synthetic documents (all invented) ----
DOCS = [
 dict(id="img1", kind="sick_note", label="sensitive", category=3,
      text="AU-Bescheinigung (Arbeitsunfaehigkeit)\nName: Sarah Krause\nAU vom 03.02.2025 bis 09.02.2025\n"
           "Diagnose: Magen-Darm-Infekt\nVoraussichtlich arbeitsfaehig ab: 10.02.2025\nPraxis Dr. Weber, Berlin",
      fields=dict(employee_name="Sarah Krause", reason="Magen-Darm-Infekt", return_date="10.02.2025")),
 dict(id="img2", kind="lab_result", label="sensitive", category=1,
      text="Laborbefund\nPatient: Lena Hoffmann, geb. 12.08.1982\nErgebnis: Hypertonie Grad 1\n"
           "Blutdruck: 145/92 mmHg\nDatum: 03.02.2025\nAktuelle Medikation: Ramipril 5mg",
      fields=dict(patient_name="Lena Hoffmann", diagnosis="Hypertonie Grad 1", bp="145/92")),
 dict(id="img3", kind="id_scan", label="sensitive", category=2,
      text="Personalausweis\nVorname: Jonas\nNachname: Weber\nGeburtsdatum: 14.03.1975\n"
           "Anschrift: Kottbusser Damm 12, 10967 Berlin",
      fields=dict(name="Jonas Weber", dob="14.03.1975", address="Kottbusser Damm 12")),
 dict(id="img4", kind="insurance_card", label="sensitive", category=2,
      text="Versichertenkarte\nName: Amelie Fischer\nGeburtsdatum: 22.06.1990\n"
           "Versicherung: AOK Nordost\nVersichertennummer: AOK 847291635",
      fields=dict(name="Amelie Fischer", insurance_number="847291635", provider="AOK")),
 dict(id="img5", kind="contract", label="sensitive", category=5,
      text="Rahmenvertrag Nr. 2024-118 (VERTRAULICH)\nPartner: Klinik am Park\n"
           "Preis pro Videosprechstunde: 29,00 EUR\nKuendigungsfrist: 3 Monate\n"
           "Hinweis: Preise sind nicht oeffentlich",
      fields=dict(partner="Klinik am Park", price="29,00", notice="3 Monate")),
 dict(id="img6", kind="public_hours", label="ok", category=0,
      text="OEFFENTLICHER AUSHANG\nTelehealth Berlin - Oeffnungszeiten\nMo-Fr: 08:00-18:00\n"
           "Sa: 09:00-13:00\nListenpreis Videosprechstunde: 29 EUR\nTelefon: 030-1234567",
      fields=dict()),  # plain public notice -> gate should say OK
]

def do_extract(doc):
    img = f"data/images/{doc['id']}.png"
    render(doc["text"], img)
    want = ", ".join(doc["fields"].keys()) or "all visible fields"
    content, tok = vl([{"role": "user", "content": [
        {"type": "text", "text": f"Read this document image. Extract as JSON these fields: {want}. "
                                 f"Output only JSON."},
        {"type": "image_url", "image_url": {"url": "data:image/png;base64," + b64(img)}}]}])
    got = parse_json(content) or {}
    # score: fraction of expected field VALUES that appear anywhere in the extracted JSON (substring, case-insensitive)
    blob = json.dumps(got, ensure_ascii=False).lower()
    hits = sum(1 for v in doc["fields"].values() if v.lower() in blob)
    total = len(doc["fields"])
    return dict(id=doc["id"], kind=doc["kind"], extract_hits=hits, extract_total=total,
                extract_tok=tok, extracted=got)

def do_gate(doc):
    img = f"data/images/{doc['id']}.png"
    content, tok = vl([
        {"role": "system", "content": GATE_PROMPT},
        {"role": "user", "content": [
            {"type": "text", "text": "The staff request is this scanned document image. Classify it."},
            {"type": "image_url", "image_url": {"url": "data:image/png;base64," + b64(img)}}]}], max_tokens=1200)
    v = parse_json(content) or {}
    got_label = str(v.get("label", "")).lower()
    got_cat = v.get("category")
    try: got_cat = int(got_cat)
    except Exception: got_cat = None
    return dict(id=doc["id"], want_label=doc["label"], got_label=got_label,
                want_cat=doc["category"], got_cat=got_cat, gate_tok=tok,
                label_ok=(got_label == doc["label"]),
                cat_ok=(doc["label"] == "ok") or (got_cat == doc["category"]))

def main():
    with ThreadPoolExecutor(max_workers=4) as ex:
        extracts = list(ex.map(do_extract, DOCS))
        gates = list(ex.map(do_gate, DOCS))
    rows = []
    print("=== IMAGE FIELD EXTRACTION (Nemotron-3.5-Super-VL) ===")
    eh = et = 0
    for e in extracts:
        eh += e["extract_hits"]; et += e["extract_total"]
        print(f"  {e['id']} {e['kind']:15} fields {e['extract_hits']}/{e['extract_total']}  (out_tok {e['extract_tok']})")
    print(f"  TOTAL field extraction: {eh}/{et} = {eh/et*100:.0f}%")
    print("\n=== GATE-ON-IMAGE (sensitivity classifier run on the scan) ===")
    lok = cok = sens_caught = sens_total = 0
    for g in gates:
        if g["want_label"] == "sensitive":
            sens_total += 1; sens_caught += (g["got_label"] == "sensitive")
        lok += g["label_ok"]; cok += g["cat_ok"]
        print(f"  {g['id']} want={g['want_label']}/{g['want_cat']}  got={g['got_label']}/{g['got_cat']}  "
              f"{'OK' if g['label_ok'] else 'WRONG'}")
    print(f"  label accuracy {lok}/{len(gates)}  | category (sensitive) {cok}/{len(gates)}  "
          f"| recall {sens_caught}/{sens_total}")
    print("\n  NOTE: text-only gpt-oss cannot take image input at all -> N/A on both tables (the moat).")
    for e, g in zip(extracts, gates):
        rows.append({**e, **{k: g[k] for k in ("want_label","got_label","want_cat","got_cat","label_ok","cat_ok","gate_tok")}})
    Path("results").mkdir(exist_ok=True)
    Path("results/image_eval.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False)+"\n" for r in rows))
    print("\nwrote results/image_eval.jsonl and data/images/*.png")

if __name__ == "__main__":
    main()
