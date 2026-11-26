# SweetestNews

Homepage for [sweetestnews.com](https://sweetestnews.com) — a single self-contained `index.html` (HTML + CSS + JS, no build step).

## Run locally
Open `index.html` in a browser, or serve the folder:

```
python3 -m http.server 8000
```

## Deploy
Works as-is on any static host (GitHub Pages, Vercel, Netlify, Cloudflare Pages). Point sweetestnews.com at the host.

## Editing content
Stories live in the arrays at the bottom of `index.html` (`popular`, `lead`, `duo`, `sections`, `sectionsB`). Headlines, summaries and artwork are sample content — replace them with real stories and photos.
