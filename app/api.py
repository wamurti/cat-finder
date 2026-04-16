import logging

import requests

from .models import Cat, parse_annonser

logger = logging.getLogger(__name__)

API_URL = "https://minakatter.sverak.se/ajax/v3/public/AnnonsService.php"


def fetch_all_cats(lan_id: int) -> list[Cat]:
    """Fetch all cats from Sverak API, iterating through all pages."""
    all_cats: list[Cat] = []
    page = 1

    while True:
        logger.info(f"Fetching page {page} for län {lan_id}...")
        resp = requests.post(API_URL, json={
            "type": "KATTLAN",
            "data": {"lan": lan_id, "page": page},
        }, timeout=30)
        resp.raise_for_status()
        data = resp.json()

        cats = parse_annonser(data)
        all_cats.extend(cats)

        total_pages = int(data.get("Data", {}).get("pages", 1))
        logger.info(f"Page {page}/{total_pages}, got {len(cats)} cats")

        if page >= total_pages:
            break
        page += 1

    logger.info(f"Total cats fetched: {len(all_cats)}")
    return all_cats
