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

## Ads
- **Google AdSense:** in `build.py`, set `ADSENSE_CLIENT = "ca-pub-..."` and run `python3 build.py`. That loads Google Auto ads on every page and writes `ads.txt`. To put Google ads in the sidebar and banner boxes too, create display ad units in AdSense and paste their IDs into `ADSENSE_SLOTS` (`box` 300×250, `tall` 300×600, `wide` 728×90).
- **House ads:** any box without a Google unit shows an ad from `content/ads.json`. Add an advertiser by adding an entry (headline, text, button label, link, theme `pink`/`dark`/`light`, and which sizes it fits).
