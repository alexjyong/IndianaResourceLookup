Website to help folks in Indiana find food pantries and their trustee offices in their county or from their address.

WARNING: Data is fetched pretty broadly. There is no expectation for 100% accuracy at this time. 
Indiana township trustee information seems to be pretty decentralized, which makes it difficult to confirm if data is good or not.

## Deploy on Vercel (free Hobby tier)

Vercel detects the Flask app in `app.py` automatically; no build settings needed.

1. Import this repo at https://vercel.com/new (or run `npx vercel` in the repo).
2. Leave all settings at their defaults and deploy.

Python is pinned to 3.12 by `.python-version`. `requirements.txt` carries hashes for
both the Python 3.11 wheels (Docker) and 3.12 wheels (Vercel); keep both when updating.
Logs show up under the project's Logs tab.

## Quick Start with Docker Compose

### First time setup:
```bash
docker compose up -d
```

### To update the application:
```bash
# Pull latest code changes
git pull

# Rebuild and restart (only rebuilds if code changed)
docker compose up -d --build
```

### Other useful commands:
```bash
# View logs
docker compose logs -f

# Stop the application
docker compose down

docker compose build --no-cache
docker compose up -d
```

## Legacy Docker Commands (if not using docker-compose)

```bash
# Build and run
docker build -t indianaresourcemap .
docker run -p 5000:5000 indianaresourcemap

# Update manually
docker build -t indianaresourcemap .
docker container ls
docker container rm -f <container id>
docker run -d -p 5000:5000 indianaresourcemap
```

## Updating trustee data

The best statewide source is Indiana's [DLGF Officials Database](https://officials.dlgf.in.gov/dlgf-officials-1.3.1/dlgf_officials).
As of December 2026 the state no longer seems to link to it, so it may disappear. To save a fresh copy (about 20 minutes):

```bash
pip install requests
python utilities/dlgf_trustee_snapshot.py
```

- It saves `utilities/data/dlgf_township_trustees.json`. The website does **not** read this file, and it isn't committed: most of it is unchecked. Keep your own copy of the old one if you want to compare.
- The state's copy is often out of date, so use it to fill gaps and don't overwrite existing data with it blindly.
- Addresses and phone numbers are public record and can be used. Many are homes or PO boxes, and PO boxes can't be pinned on the map.
- In December 2026, blank phones and addresses were filled only where a county or other local website let us check the entry. The rest stay blank until the January rerun.
- New `Website` links were checked the same day: each page had to load and name the right township in the right county. A link that loads can still be an expired domain for sale or a same-named township in another state, so look at the page.
- **Run it again in late January 2027.** Trustees elected in November 2026 take office January 1.
- Township lookups use the boundary map (`indiana_townships.geojson`), not these addresses.

PRs welcome.
