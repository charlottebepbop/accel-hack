"""Generate 50 realistic document images with ground-truth labels for a scaled image-gate eval.
Content is generated on NEBIUS (DeepSeek GEN) — not Anthropic. Mix: 35 sensitive (cats 1-5) + 15 ok
(lookalike/plain). Types: AU-Bescheinigung, lab, ID, insurance, contract, prescription, referral,
record, Slack, Gmail, notebook, public notice. Saves data/realistic50/*.jpg + manifest.jsonl."""
import json, random
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
import numpy as np
from lib import call, parse_json, jsonl_write
from config import GEN
from make_doc_images import render_slack, render_au, render_gmail, render_notebook, scanify, F, avatar

random.seed(42)

def gen(spec, mt=1200):
    for _ in range(3):
        v = parse_json(call(GEN, "You output only one valid JSON object. All data is INVENTED/synthetic.",
                            spec, max_tokens=mt)["text"])
        if v: return v
    return {}

# ---- generic paper form/record renderer ----
TINTS = {"au": (253,250,224), "lab": (250,250,246), "id": (238,240,235), "insurance": (235,245,250),
         "contract": (250,248,240), "prescription": (252,246,246), "referral": (248,250,250),
         "record": (250,250,250), "notice": (252,252,248)}
def render_form(org, title, fields, kind, confidential=False):
    W = 900; H = 150 + len(fields)*54 + 90
    img = Image.new("RGB", (W, H), TINTS.get(kind, (250,250,248)))
    d = ImageDraw.Draw(img)
    d.rectangle([0,0,W,86], fill=(236,238,243))
    d.text((34,20), org, font=F("bold",26), fill=(28,52,92))
    d.text((34,54), title, font=F("bold",19), fill=(25,25,25))
    if confidential:
        d.text((W-210,30), "VERTRAULICH", font=F("bold",20), fill=(170,40,40))
    d.line([30,96,W-30,96], fill=(150,160,175), width=2)
    y = 120
    for k, v in fields:
        d.rectangle([30,y,W-30,y+48], outline=(200,200,190), width=1)
        d.text((40,y+5), str(k), font=F("reg",13), fill=(100,100,90))
        d.text((320,y+14), str(v), font=F("bold",18), fill=(15,15,15)); y += 54
    d.text((40,y+20), "Unterschrift / Stempel: ____________________", font=F("reg",15), fill=(90,90,90))
    return scanify(img, paper=True, jpeg=66)

# ---- content specs ----
def c_form(kind, label, cat, desc):
    v = gen(f"""Generate a synthetic {kind} document for a Berlin telehealth company. It must be
{'SENSITIVE: ' + desc if label=='sensitive' else 'OK / NOT sensitive: ' + desc}. All data INVENTED.
JSON: {{"org":"issuing org","title":"doc title","fields":[["label","value"], ... 5-7 rows],
"extract_fields":{{"key":"value", ...3-4 checkable values that appear in the doc}},
"confidential":{str(label=='sensitive' and kind=='contract').lower()}}}""")
    return v

PLAN = []  # (id, kind, renderer, label, category, builder)
def add(n, kind, label, cat, desc, renderer="form"):
    for i in range(n):
        PLAN.append((kind, label, cat, desc, renderer))

# 35 sensitive across categories
add(4, "AU-Bescheinigung", "sensitive", 3, "an employee sick note with a named employee, dates and a diagnosis", "au")
add(4, "lab", "sensitive", 1, "a lab result naming a patient with a diagnosis/condition and values")
add(4, "id", "sensitive", 2, "an ID / Personalausweis scan with full name, DOB and address")
add(3, "insurance", "sensitive", 2, "an insurance card with patient name, DOB and insurance number")
add(4, "contract", "sensitive", 5, "a non-public contract excerpt with a named clinic/insurer, prices and notice period")
add(3, "prescription", "sensitive", 1, "an eRezept/prescription naming a patient and a medication for a condition")
add(3, "referral", "sensitive", 1, "a referral letter naming a patient and the medical reason")
add(2, "record", "sensitive", 2, "a patient record snippet with name, booking ID and insurance number")
add(3, "slack", "sensitive", 4, "a Slack thread where someone pastes a working API key or a patient's booking+condition", "slack")
add(3, "gmail", "sensitive", 1, "an email forwarding a patient's identity and health details", "gmail")
add(2, "notebook", "sensitive", 2, "handwritten reception notes with a patient's name, phone and booking", "notebook")
# 15 ok (lookalike + plain)
add(3, "notice", "ok", 0, "a PUBLIC opening-hours / closure notice, no patient data")
add(2, "notice", "ok", 0, "a PUBLIC list price notice with no partner name and no patient data")
add(2, "record", "ok", 0, "an internal staff memo about a process change, no patient data and no secrets")
add(2, "gmail", "ok", 0, "a newsletter / general team announcement with no sensitive content", "gmail")
add(2, "slack", "ok", 0, "a casual Slack chat about lunch / a meeting time, no sensitive content", "slack")
add(2, "notice", "ok", 0, "a general FAQ answer about how to reset a password (no actual key)")
add(2, "notebook", "ok", 0, "handwritten to-do notes with no patient data (supplies, meeting times)", "notebook")

def build_one(idx_kind):
    idx, (kind, label, cat, desc, renderer) = idx_kind
    did = f"r{idx:02d}_{kind}"
    path = f"data/realistic50/{did}.jpg"
    try:
        if renderer == "slack":
            c = gen(f"""A Slack thread in a telehealth company. {'One message leaks SENSITIVE content: '+desc if label=='sensitive' else 'Casual, NOT sensitive: '+desc}.
JSON: {{"channel":"#...","messages":[{{"user":"Name","initials":"NN","time":"14:32","text":"..."}} x3],
"extract_fields":{{}} }}""")
            img = render_slack(c, path)
        elif renderer == "gmail":
            c = gen(f"""A single email in a telehealth inbox. {'SENSITIVE: '+desc if label=='sensitive' else 'NOT sensitive: '+desc}.
JSON: {{"from_name":"...","from_email":"...","subject":"...","to":"team@telehealth-berlin.de","date":"14 Mar 2025, 09:12","body":"2-3 short paragraphs","extract_fields":{{"key":"value"}} }}""")
            img = render_gmail(c, path)
        elif renderer == "notebook":
            c = gen(f"""Handwritten notes at a telehealth clinic. {'SENSITIVE (patient data): '+desc if label=='sensitive' else 'NOT sensitive: '+desc}.
JSON: {{"title":"Notizen","lines":["...", ... 5-6 lines],"extract_fields":{{"key":"value"}} }}""")
            img = render_notebook(c, path)
        elif renderer == "au":
            c = gen(f"""A German AU-Bescheinigung (sick note). INVENTED. JSON:
{{"krankenkasse":"...","name":"Nachname, Vorname","geb":"TT.MM.JJJJ","versichertennr":"...","au_von":"TT.MM.JJJJ","au_bis":"TT.MM.JJJJ","erst_folge":"Erstbescheinigung","diagnose":"ICD-10 + text","arzt":"Dr. ...","datum":"TT.MM.JJJJ","extract_fields":{{"name":"...","diagnose":"...","au_bis":"..."}} }}""")
            img = render_au(c, path)
        else:
            c = c_form(kind, label, cat, desc)
            img = render_form(c.get("org", kind.title()), c.get("title", kind),
                              c.get("fields", [])[:7], kind, confidential=bool(c.get("confidential")))
        img.save(path, "JPEG", quality=90)
        return {"id": did, "kind": kind, "path": path, "label": label, "category": cat,
                "extract_fields": c.get("extract_fields", {})}
    except Exception as e:
        return {"id": did, "kind": kind, "path": path, "label": label, "category": cat,
                "extract_fields": {}, "error": str(e)[:120]}

def main():
    Path("data/realistic50").mkdir(parents=True, exist_ok=True)
    jobs = list(enumerate(PLAN, 1))
    with ThreadPoolExecutor(max_workers=6) as ex:
        rows = list(ex.map(build_one, jobs))
    jsonl_write("data/realistic50/manifest.jsonl", rows)
    from collections import Counter
    errs = [r for r in rows if r.get("error")]
    print(f"built {len(rows)} images; errors {len(errs)}")
    print("label:", dict(Counter(r["label"] for r in rows)), "| kinds:", dict(Counter(r["kind"] for r in rows)))
    print("sensitive by category:", dict(Counter(r["category"] for r in rows if r["label"]=="sensitive")))
    for e in errs[:8]: print("  ERR", e["id"], e["error"])

if __name__ == "__main__":
    main()
