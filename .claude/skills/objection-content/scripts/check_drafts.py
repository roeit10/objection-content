#!/usr/bin/env python3
"""Check every draft before the user sees it - privacy and invented facts.

1. No client from the calls is identifiable: client names, their business names (from the conversation titles)
   must not appear in any draft.
2. No number that is not in business.md (prices, results, percentages). Dates and "4 שבועות"-style plan words
   are allowed through the ALLOW list.
3. Every proof placeholder is reported, so the user knows what is still missing.
4. No long dash.

Usage: python3 check_drafts.py <work>/calls.json context/business.md <drafts-folder> [ads.md ...]
Exit 1 if anything must be fixed.
"""
import json, re, sys
from pathlib import Path

calls = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
biz = Path(sys.argv[2]).read_text(encoding="utf-8")
targets = []
for t in sys.argv[3:]:
    p = Path(t)
    targets += sorted(p.glob("*.md")) if p.is_dir() else [p]

STOP = {"שיחת", "היכרות", "תמלול", "TIMELESS", "סטודיו", "קליניקת", "משרד", "הגן", "של", "המספרה", "מאפיית",
        "נגריית", "מוסך", "צילום", "ייעוץ", "טיפול", "אימון", "כושר", "אישי", "רגשי", "חתונות", "שיעורים",
        "פרטיים", "במתמטיקה", "ראיית", "חשבון", "לעסקים", "קטנים", "אוכל", "ביתי", "לאירועים", "מכונאות",
        "כללית", "יוגה", "ופילאטיס", "גן", "ילדים", "פרטי", "מאפייה", "שכונתית", "משכנתאות", "מטבחים",
        "ורהיטים", "בהתאמה", "פרחי", "השדה", "דיאטנית", "Oct", "Nov", "Dec", "2026"}
names = set()
for c in calls:
    for who in c["clients"]:
        for w in who.split():
            if len(w) >= 2 and w not in STOP:
                names.add(w)
    title = re.split(r"[-|]", c["title"].replace("תמלול TIMELESS:", ""))
    for part in title[1:2]:  # the client business name sits after "שיחת היכרות -"
        for w in part.split():
            if len(w) >= 3 and w not in STOP and not w.isdigit():
                names.add(w)
seller_words = {w for c in calls for l in c["lines"] if l["role"] == "seller" for w in l["who"].split()}
names -= seller_words
biz_numbers = set(re.findall(r"\d[\d,.]*", biz))
ALLOW = re.compile(r"^([0-9]|[1-5][0-9]|60|2026|2027)$")  # 0-60: reel seconds, counts like "3 טעויות"
PROOF = re.compile(r"\[הוכחה אמיתית נדרשת[^\]]*\]")

bad = 0
for f in targets:
    text = f.read_text(encoding="utf-8")
    issues = []
    for nm in sorted(names):
        # short names (אלה, דנה) are also everyday words - match them only as a whole word, no prefixes
        pre = "" if len(nm) <= 3 else "[ולבהשמכ]{0,2}"
        if re.search(rf"(?<![\w]){pre}{re.escape(nm)}(?![\w])", text):
            if len(nm) <= 3:
                issues.append(f"⚠️ '{nm}' - שם של לקוח מהשיחות וגם מילה רגילה. לבדוק שזו לא הלקוחה")
            else:
                issues.append(f"❌ שם מזהה מהשיחות: '{nm}' - להחליף בתיאור כללי ('בעלת סטודיו לכושר')")
    for num in set(re.findall(r"\d[\d,.]*", text)):
        clean = num.rstrip(".,")
        if clean not in biz_numbers and not ALLOW.match(clean):
            issues.append(f"⚠️ מספר שלא מופיע ב-business.md: {clean} - להוריד, או לוודא שזה לא טענה")
    if "—" in text or "–" in text:
        issues.append("❌ קו מפריד ארוך - להחליף במקף רגיל")
    proofs = PROOF.findall(text)
    if issues:
        bad += sum(1 for i in issues if i.startswith("❌"))
    status = "תקין" if not issues else f"{len(issues)} הערות"
    print(f"{f.name}: {status}" + (f" · {len(proofs)} מקומות להוכחה אמיתית" if proofs else ""))
    for i in issues:
        print("   " + i)
print(f"\nנבדקו {len(targets)} קבצים · {len(names)} שמות מהשיחות נבדקו · {bad} לתיקון חובה")
sys.exit(1 if bad else 0)
