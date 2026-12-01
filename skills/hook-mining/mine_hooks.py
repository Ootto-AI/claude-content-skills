#!/usr/bin/env python3
"""Turn a CSV of real, top-performing hooks into ranked, theme-bucketed mining data (Bilingual EN + AR).

This does the MECHANICAL half of hook mining — loading a CSV whose column names you cannot predict,
ranking by whatever performance metric it happens to carry, sorting each hook into a psychological
pattern, and marking the power words already doing the work. Supports both English and Arabic (with
Arabic-Indic digits, Tashkeel/Tatweel normalization, and Arabic psychological patterns).

  python mine_hooks.py hooks.csv                 # → hooks.mined.json + a readable summary
  python mine_hooks.py hooks.csv --top 40        # only the top 40 performers
  python mine_hooks.py --selftest                # verify the parsing/bucketing logic
"""
import csv, json, re, sys, unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ARABIC_DIGITS_MAP = str.maketrans("٠١٢٣٤٥٦٧٨٩٫٬", "0123456789.,")
TASHKEEL_RE = re.compile(r"[\u064B-\u065F\u0670\u0640]")


def normalize_ar(text: str) -> str:
    s = unicodedata.normalize("NFC", text or "")
    s = TASHKEEL_RE.sub("", s)
    s = re.sub(r"[أإآٱ]", "ا", s)
    s = re.sub(r"ة\b", "ه", s)
    return s


# a hook's psychological pattern — what makes it work, and therefore what must NOT change in a remix
PATTERNS = [
    (
        "result-proof",
        r"^\bi\b.*\b(made|built|got|hit|earned|grew|went from|turned)\b"
        r"|\b\d[\d,.]*(k|m)?\+?\s*(views|followers|subs|leads|sales|\$)"
        r"|(حققت|حصلت|ربحت|وفرت|وصلت|بنيت).*\d"
        r"|\d[\d,.]*\s*(الف|مليون|مشاهده|متابع|عميل|دولار)",
    ),
    (
        "time-bound",
        r"\bin\s+\d+\s*(second|minute|hour|day|week|month|year)s?\b"
        r"|\bfor\s+\d+\s*(day|week|month)s?\b"
        r"|في\s+\d+\s*(ثانيه|ثوان|دقيقه|دقائق|ساعه|ساعات|يوم|ايام|اسبوع|اشهر|شهر)",
    ),
    (
        "contrarian",
        r"\byou'?re\s+(doing|using|making)\b.*\bwrong\b|\bstop\s+\w+ing\b|\bnobody\s+tells\b|\bunpopular\b"
        r"|(تستخدم|تفعل).*خطا|توقف عن|لا احد يخبرك|عكس ما تظن",
    ),
    (
        "secret-gap",
        r"\b(nobody|no one|99%|most people)\b.*\b(knows?|talks?|realiz)|\bsecret\b|\bhidden\b|\bnever\s+told\b"
        r"|(99%|اغلب الناس|لا احد).*(يعرف|يتحدث)|سر\b|مخفي",
    ),
    (
        "listicle",
        r"^\d+\s+\w+|\b(these|top)\s+\d+\b|^(افضل|اهم|هؤلاء)\s+\d+",
    ),
    (
        "how-to",
        r"^\bhow\s+(to|i)\b|\bthis is how\b|\bhere'?s how\b|^(كيف|طريقه|هكذا)\s+",
    ),
    (
        "warning-fear",
        r"\b(don'?t|never|stop|avoid|warning|mistake|killing|ruining|before you)\b"
        r"|^(لا تفعل|اياك|احذر|تحذير)|خطا قاتل|قبل ان",
    ),
    (
        "newsjack",
        r"\bjust\s+(shipped|dropped|launched|released|announced)\b|\bnew\b.*\b(update|feature|model)\b"
        r"|(اطلقت|اعلنت|اصدرت)\s+للتو|تحديث جديد|نموذج جديد",
    ),
    (
        "comparison",
        r"\bvs\.?\b|\bversus\b|\binstead of\b|\bbetter than\b|\bمقابل\b|بدل من|افضل من",
    ),
    (
        "question",
        r"^\b(what|why|how|who|when|can|do|did|is|are|should)\b.*\?|^(لماذا|كيف|هل|متى|ما|من)\b.*[\?؟]",
    ),
    (
        "curiosity-tease",
        r"\bthis\s+(one|is)\b|\bwatch\s+this\b|\bwait\b|\buntil\b|شاهد حتى النهايه|انتظر للنهايه",
    ),
]

POWER_EN = {
    "free", "secret", "hidden", "proven", "instantly", "instant", "actually", "literally", "nobody", "everyone",
    "crazy", "insane", "illegal", "hack", "ultimate", "brutal", "exact", "stop", "never", "always", "worst", "best",
    "broken", "dead", "killing", "ruining", "genius", "stupid", "obsessed", "addictive", "unfair", "weird", "dirty",
    "banned", "forbidden", "shocking", "wild", "real", "truth", "lie", "mistake", "fastest", "easiest", "only",
}

POWER_AR = {
    "مجانا", "مجاني", "سر", "مخفي", "فورا", "حقيقي", "توقف", "خطا", "افضل", "اسوا",
    "مستحيل", "اسرع", "اسهل", "خطير", "ممنوع", "صادم", "فعلا", "حرفيا", "الوحيد", "احذر",
}


def norm(s):
    return re.sub(r"\s+", " ", (s or "").strip())


def pick_col(fields, wants, avoid=()):
    """CSV headers are never what you expect — score each column against the words we want."""
    best, score = None, 0
    for f in fields or []:
        low = (f or "").lower()
        if any(a in low for a in avoid):
            continue
        s = sum(2 if w == low else 1 for w in wants if w in low)
        if s > score:
            best, score = f, s
    return best


def to_num(v):
    raw = normalize_ar(str(v or "")).translate(ARABIC_DIGITS_MAP).lower()
    mult = 1.0
    if "مليون" in raw or raw.endswith("m"):
        mult = 1_000_000.0
    elif "الف" in raw or raw.endswith("k"):
        mult = 1_000.0
    cleaned = re.sub(r"[^\d.]", "", raw)
    if not cleaned:
        return 0.0
    try:
        return float(cleaned) * mult
    except ValueError:
        return 0.0


def pattern_of(hook):
    h = normalize_ar((hook or "").lower()).translate(ARABIC_DIGITS_MAP)
    for name, rx in PATTERNS:
        if re.search(rx, h):
            return name
    return "plain-statement"


def power_words(hook):
    low = (hook or "").lower()
    en_hits = {w for w in re.findall(r"[a-z']+", low) if w in POWER_EN}
    ar_norm = normalize_ar(low)
    ar_tokens = re.findall(r"[\u0621-\u064A]+", ar_norm)
    ar_hits = set()
    for tok in ar_tokens:
        if tok in POWER_AR:
            ar_hits.add(tok)
        elif len(tok) > 3 and tok.startswith(("ال", "و", "ف", "ب", "ل")) and tok[1:] in POWER_AR:
            ar_hits.add(tok[1:])
        elif len(tok) > 4 and tok.startswith("ال") and tok[2:] in POWER_AR:
            ar_hits.add(tok[2:])
    return sorted(en_hits | ar_hits)


def mine(rows, fields, top=None):
    hcol = pick_col(fields, ["hook", "title", "caption", "text", "headline", "الخطاف", "العنوان"], avoid=("url", "link", "id"))
    pcol = pick_col(fields, ["view", "play", "score", "like", "engagement", "reach", "performance", "مشاهدات"])
    out = []
    for r in rows:
        hook = norm(r.get(hcol) if hcol else next((v for v in r.values() if v and len(str(v)) > 12), ""))
        if not hook or len(hook) < 8:
            continue
        out.append({
            "hook": hook,
            "metric": to_num(r.get(pcol)) if pcol else 0.0,
            "pattern": pattern_of(hook),
            "power_words": power_words(hook),
            "words": len(hook.split()),
        })
    out.sort(key=lambda d: -d["metric"])
    if top:
        out = out[:top]
    buckets = defaultdict(list)
    for h in out:
        buckets[h["pattern"]].append(h)
    return {
        "hook_column": hcol,
        "metric_column": pcol,
        "total": len(out),
        "buckets": {k: v for k, v in sorted(buckets.items(), key=lambda kv: -len(kv[1]))},
        "power_word_frequency": Counter(w for h in out for w in h["power_words"]).most_common(20),
    }


def selftest():
    fields = ["Video URL", "Hook Text", "Views"]
    rows = [
        {"Hook Text": "How I got 64,000 views with one reel", "Views": "64.8k", "Video URL": "x"},
        {"Hook Text": "You're using Claude wrong", "Views": "12000", "Video URL": "x"},
        {"Hook Text": "5 skills nobody is using", "Views": "3.1M", "Video URL": "x"},
        {"Hook Text": "Claude just shipped a new model", "Views": "900", "Video URL": "x"},
        {"Hook Text": "توقف عن استخدام الذكاء الاصطناعي خطأ في 5 ثوان", "Views": "٨٥.٥ ألف", "Video URL": "ar1"},
        {"Hook Text": "short", "Views": "5", "Video URL": "x"},
    ]
    r = mine(rows, fields)
    assert r["hook_column"] == "Hook Text", r["hook_column"]
    assert r["metric_column"] == "Views", r["metric_column"]
    assert r["total"] == 5, r["total"]
    assert to_num("3.1M") == 3_100_000 and to_num("64.8k") == 64_800
    assert to_num("٨٥.٥ ألف") == 85_500 and to_num("٣.١ مليون") == 3_100_000
    assert pattern_of("You're using Claude wrong") == "contrarian"
    assert pattern_of("توقف عن استخدام الذكاء الاصطناعي خطأ") == "contrarian"
    assert pattern_of("حققت 120 ألف مشاهدة في 3 أيام") == "result-proof"
    assert "توقف" in power_words("توقف عن هذا الخطأ فوراً")
    assert "nobody" in power_words("5 skills nobody is using")
    print("selftest OK (EN + AR bilingual verified)")


def _parse_top(argv):
    for i, arg in enumerate(argv):
        if arg == "--top" and i + 1 < len(argv):
            try:
                return int(argv[i + 1])
            except ValueError:
                return None
        if arg.startswith("--top="):
            try:
                return int(arg.split("=", 1)[1])
            except ValueError:
                return None
    return None


def main():
    if "--selftest" in sys.argv:
        return selftest()
    top = _parse_top(sys.argv[1:])
    args = []
    skip_next = False
    for a in sys.argv[1:]:
        if skip_next:
            skip_next = False
            continue
        if a == "--top":
            skip_next = True
            continue
        if a.startswith("--"):
            continue
        args.append(a)
    if not args:
        print(__doc__)
        sys.exit(1)
    src = Path(args[0])
    with src.open(newline="", encoding="utf-8-sig") as f:
        rd = csv.DictReader(f)
        res = mine(list(rd), rd.fieldnames, top)
    out = src.with_suffix(".mined.json")
    out.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"hook column   : {res['hook_column']}\nmetric column : {res['metric_column']}\nhooks mined   : {res['total']}\n")
    for name, hooks in res["buckets"].items():
        print(f"  {name:18s} {len(hooks):3d}   e.g. {hooks[0]['hook'][:70]!r}")
    print(f"\ntop power words: {', '.join(w for w, _ in res['power_word_frequency'][:12])}")
    print(f"\n→ {out}   (feed this to Claude, then follow SKILL.md to remix)")


if __name__ == "__main__":
    main()
