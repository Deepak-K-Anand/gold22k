# 22K Gold Rate (PWA)

Daily 22K gold rate, installable on a phone, works offline.

## Deploy on GitHub Pages
1. Create a repo and push this folder to `main`.
2. Repo **Settings → Pages → Source: GitHub Actions**.
3. **Actions → Update rates and deploy → Run workflow**.
4. Open the Pages URL on your phone. Chrome: menu → **Add to Home screen**. iOS Safari: Share → **Add to Home Screen**.

## Run locally
    python3 scripts/fetch_rates.py
    python3 -m http.server 8000 -d site

## Data
    GET https://cmsapi.groww.in/api/v1/metal-rates/country/graph?metal=gold&purity=TWENTY_TWO&range=ALL

- INR per gram, India-level, from Groww. It does not match IBJA's published 916 rate. No GST or making charges.
- The app shows when rates were last fetched, from `site/data/status.json`. The script writes it; it is not committed.
- The workflow runs hourly from 09:47 to 19:47 IST. GitHub may start scheduled runs late.
- The API sends no CORS header to other origins, so the workflow fetches it server-side into `site/data/rates.json`.
- Each run merges into the saved file, so history keeps growing.
- It is undocumented and may change. A failed fetch keeps the last good data and marks the run red.
- Check Groww's terms before sharing the site publicly.
