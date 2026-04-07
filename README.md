# 📰 News Automation Bot — Setup Guide

Roz subah automatically news scrape karo, 3 languages mein translate karo, aur X par post karo. Bilkul free (GitHub Actions).

---

## 📁 File Structure

```
news_bot/
├── main.py            ← Entry point
├── scraper.py         ← RSS feed fetcher
├── translator.py      ← Claude API translator
├── poster.py          ← X / Twitter poster
├── requirements.txt
└── .github/
    └── workflows/
        └── news_bot.yml   ← GitHub Actions schedule
```

---

## 🔑 Step 1 — API Keys Hasil Karo

### A. Anthropic API Key (Claude)
1. https://console.anthropic.com par jao
2. "API Keys" → "Create Key"
3. Key copy kar lo

### B. X (Twitter) API Keys
1. https://developer.x.com par jao
2. "Create Project" → "Create App"
3. App ko **Read + Write** permissions do
4. "Keys and Tokens" se ye 4 cheezein copy karo:
   - API Key
   - API Secret
   - Access Token
   - Access Token Secret

---

## 🐙 Step 2 — GitHub Repository Banao

```bash
# Local mein
git init news_bot
cd news_bot
# Saari files yahan copy karo
git add .
git commit -m "Initial commit"

# GitHub par new repo banao, phir:
git remote add origin https://github.com/YOUR_USERNAME/news_bot.git
git push -u origin main
```

---

## 🔒 Step 3 — Secrets GitHub mein Add Karo

GitHub repo → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**

| Secret Name         | Value                        |
|---------------------|------------------------------|
| `ANTHROPIC_API_KEY` | sk-ant-...                   |
| `X_API_KEY`         | Twitter API Key              |
| `X_API_SECRET`      | Twitter API Secret           |
| `X_ACCESS_TOKEN`    | Twitter Access Token         |
| `X_ACCESS_SECRET`   | Twitter Access Token Secret  |

---

## ⏰ Step 4 — Schedule Customize Karo

`news_bot.yml` mein cron line:
```yaml
- cron: "0 3 * * *"   # 8:00 AM Pakistan time (UTC+5)
```

Doosre times ke liye:
- `"0 2 * * *"` = 7:00 AM Pakistan
- `"0 5 * * *"` = 10:00 AM Pakistan
- `"0 3,9 * * *"` = 8:00 AM aur 2:00 PM (din mein 2 baar)

---

## 🧪 Step 5 — Test Karo

GitHub → **Actions** tab → **Daily News Bot** → **Run workflow** (manual trigger)

Log mein dekhoge:
```
Fetching: Dawn...
Fetching: Geo News...
Found 12 new articles
Processing: Pakistan economy...
  ✓ Posted urdu version
  ✓ Posted hindi version
  ✓ Posted english version
Done! Processed 5 articles.
```

---

## ✏️ Customizations

### News sources add/remove karo:
`scraper.py` mein `RSS_FEEDS` list edit karo.

### Post count change karo:
`main.py` mein:
```python
POSTS_PER_RUN = 10   # Roz 10 articles
```

### Delay between posts:
```python
DELAY_BETWEEN = 60   # 60 seconds gap (conservative)
```

### Sirf Urdu mein post karna ho:
`main.py` mein:
```python
LANGUAGES = ["urdu"]
```

---

## ⚠️ X API Limits

Free tier:
- 500 tweets/month allowed
- 3 languages × 5 articles = 15 tweets/day = 450/month ✅ (safe!)

Agar zyada chahiye: Basic plan ($100/month) consider karo.

---

## 🛠 Troubleshooting

| Problem | Solution |
|---------|----------|
| "Authentication error" | X API keys dobara check karo, Read+Write permissions |
| "Rate limit hit" | `DELAY_BETWEEN` badha do (60 → 120) |
| "No articles found" | RSS feed URL test karo browser mein |
| "JSON parse error" | Claude model mein issue, retry hoga next run |
