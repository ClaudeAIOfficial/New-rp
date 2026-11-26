# SweetestNews

Static news site for [sweetestnews.com](https://sweetestnews.com). No framework and no build dependencies beyond Python 3.

## Structure
- `content/articles.json`: every story (title, date, category, summary, body, image, credit, source link)
- `build.py`: generates `index.html`, `news.html`, `about.html` and `articles/<slug>.html`
- `assets/style.css`, `assets/site.js`: shared styles and scripts (menu, search, newsletter)

## Add a story
1. Add an entry to `content/articles.json` (copy an existing one).
2. Optionally place it on the homepage by adding its slug to `HOME` in `build.py`.
3. Run `python3 build.py` and commit the generated files.

## Images and sources
Stories are written by SweetestNews from official U.S. government sources (NASA, USGS). Photos load directly from the agencies' servers and are credited on each page exactly as the agency credits them. U.S. government works are generally public domain; partner credits (JPL-Caltech, ESA, STScI) are kept as given.

## Deploy
Any static host works (GitHub Pages: Settings → Pages → branch `main`, folder `/`).
