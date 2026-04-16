import logging

import requests

logger = logging.getLogger(__name__)


def send_discord_notification(webhook_url: str, cats: list[dict]):
    """Send Discord embed messages for new matching cats."""
    if not cats:
        return

    for cat in cats:
        kon_text = "Hane" if cat["kon"] == "M" else "Hona"
        uppfodare = f"{cat['uppfodare_fornamn']} {cat['uppfodare_efternamn']}".strip()
        fodd = cat["fodd"][:10] if cat["fodd"] else "Okänt"

        fields = [
            {"name": "Ras", "value": cat["ras_namn"] or cat["ras"], "inline": True},
            {"name": "Färg", "value": cat["farg"] or "-", "inline": True},
            {"name": "Kön", "value": kon_text, "inline": True},
            {"name": "Född", "value": fodd, "inline": True},
            {"name": "Ort", "value": cat["ort"] or "-", "inline": True},
            {"name": "Status", "value": cat["statustext"] or "-", "inline": True},
        ]

        if cat["pris"]:
            fields.append({"name": "Pris", "value": f"{cat['pris']} kr", "inline": True})

        if uppfodare:
            fields.append({"name": "Uppfödare", "value": uppfodare, "inline": True})

        embed = {
            "title": f"🐱 {cat['rubrik'] or cat['namn']}",
            "description": f"Ny katt som matchar dina kriterier!",
            "color": 0x7289DA,
            "fields": fields,
        }

        payload = {"embeds": [embed]}

        try:
            resp = requests.post(webhook_url, json=payload, timeout=10)
            resp.raise_for_status()
            logger.info(f"Discord notification sent for {cat['namn']}")
        except requests.RequestException as e:
            logger.error(f"Failed to send Discord notification for {cat['namn']}: {e}")
            raise
