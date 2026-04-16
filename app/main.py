import logging
import os
import sys
from datetime import datetime

from .api import fetch_all_cats
from .db import init_db, upsert_cat, get_unnotified_cats, mark_notified
from .discord import send_discord_notification

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


def main():
    webhook_url = os.environ.get("DISCORD_WEBHOOK_URL", "")
    lan_id = int(os.environ.get("LAN_ID", "11"))
    db_path = os.environ.get("DB_PATH", "/data/cats.db")
    born_after_str = os.environ.get("BORN_AFTER", "2026-04-01")
    born_after = datetime.strptime(born_after_str, "%Y-%m-%d")

    if not webhook_url:
        logger.warning("DISCORD_WEBHOOK_URL not set - notifications will be skipped")

    logger.info(f"Starting cat-finder: län={lan_id}, born_after={born_after_str}")

    # Fetch all cats from API
    all_cats = fetch_all_cats(lan_id)

    # Split into matched and filtered
    matched = [c for c in all_cats if c.fodd and c.fodd >= born_after and c.status != 2]
    filtered = [c for c in all_cats if not c.fodd or c.fodd < born_after or c.status == 2]

    logger.info(f"Matched: {len(matched)}, Filtered out: {len(filtered)}")

    # Save to database
    conn = init_db(db_path)
    new_count = 0
    try:
        for cat in matched:
            is_new = upsert_cat(conn, cat, matched=True)
            if is_new:
                new_count += 1
        for cat in filtered:
            upsert_cat(conn, cat, matched=False)
        conn.commit()

        logger.info(f"New matched cats: {new_count}")

        # Send Discord notifications for new cats
        if webhook_url:
            unnotified = get_unnotified_cats(conn)
            if unnotified:
                logger.info(f"Sending notifications for {len(unnotified)} cats...")
                send_discord_notification(webhook_url, unnotified)
                mark_notified(conn, [c["id"] for c in unnotified])
                logger.info("Notifications sent and marked")
            else:
                logger.info("No new cats to notify about")
        else:
            logger.info("Skipping notifications (no webhook URL)")
    finally:
        conn.close()

    logger.info("Done!")


if __name__ == "__main__":
    main()
