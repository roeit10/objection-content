# תמונות - רק לתכנים שנבחרו

**תמיד:** פרומפט באנגלית בכל פוסט וקרוסלה. **אופציונלי:** ייצור דרך OpenRouter, רק אם יש מפתח, ורק לתכנים
שהמשתמש בחר. אין מפתח → הפרומפטים מוכנים להדבקה בכל כלי. זו ריצה מוצלחת.

## המפתח - בקובץ, לא בצ'אט

אין `.env` עם `OPENROUTER_API_KEY` והמשתמש רוצה תמונות:
1. יוצרים `.env` עם השורה `OPENROUTER_API_KEY=` (ומוודאים ש-`.env` ב-`.gitignore`).
2. פותחים לו את הקובץ (`open .env` במק / `notepad .env` בווינדוס), ומבקשים להדביק שם ולשמור.
3. **לעולם לא** מבקשים להדביק את המפתח בצ'אט, ולא מציגים אותו בפלט.

## הפרומפט

`<subject and action> · <setting> · <lighting> · <composition> · <mood> · <style>` · **no text in image**.
נגזר מהטיוטה עצמה, לא מהנושא הכללי. מיתוג: צבעים מ-`context/brand.md` / `sales-theme.json` כ"color palette".
**לא** פנים של לקוחות אמיתיים, **לא** "לפני/אחרי" מזויף של תוצאה.

## הקריאה

```bash
set -a; . ./.env; set +a
mkdir -p "$O/images" .cache
curl -s -X POST "https://openrouter.ai/api/v1/images" \
  -H "Authorization: Bearer $OPENROUTER_API_KEY" -H "Content-Type: application/json" \
  -d '{"model":"google/gemini-3.1-flash-image","prompt":"<הפרומפט>","n":1,"aspect_ratio":"4:5","resolution":"2K"}' \
  > .cache/img.json
python3 -c "import json,base64,sys;d=json.load(open('.cache/img.json'));open(sys.argv[1],'wb').write(base64.b64decode(d['data'][0]['b64_json']))" "$O/images/<שם>.png"
```

- **מסתכלים על כל תמונה** (כלי Read) לפני מסירה: יש טקסט שבור? פנים מעוותות? → מייצרים שוב פעם אחת או
  אומרים.
- מדווחים עלות (`usage.cost` בתשובה), בערך 0.10$ לתמונה ב-2K.
- נכשל (401/402) → אומרים במשפט מה הבעיה (מפתח / קרדיט), והפרומפטים נשארים.
