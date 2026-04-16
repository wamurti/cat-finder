# Cat Finder

Hämtar kattannonser från [Sveraks](https://minakatter.sverak.se) API och skickar Discord-notifieringar när nya katter dyker upp som matchar dina kriterier.

## Vad den gör

1. Hämtar alla kattannonser för ett valt län (alla sidor)
2. Filtrerar på födelsedatum och status (tingade katter exkluderas)
3. Sparar matchade och filtrerade katter i en SQLite-databas
4. Skickar ett Discord-meddelande per ny matchande katt (ingen dubbel-notifiering)

## Kör lokalt

```bash
pip install -r requirements.txt

DISCORD_WEBHOOK_URL=<din-webhook-url> \
DB_PATH=./data/cats.db \
python3 -m app.main
```

## Kör med Docker

```bash
docker compose build

DISCORD_WEBHOOK_URL=<din-webhook-url> docker compose run --rm cat-finder
```

SQLite-databasen sparas i `./data/cats.db`.

## Schemalägg på Raspberry Pi

Lägg till i crontab (`crontab -e`) för att köra varje timme:

```
0 * * * * cd /path/to/cat-finder && DISCORD_WEBHOOK_URL=<din-webhook-url> docker compose run --rm cat-finder >> /var/log/cat-finder.log 2>&1
```

## Miljövariabler

| Variabel | Beskrivning | Default |
|---|---|---|
| `DISCORD_WEBHOOK_URL` | Discord webhook-URL | *(obligatorisk för notifieringar)* |
| `LAN_ID` | Län-ID för Sveraks API | `11` (Stockholm) |
| `BORN_AFTER` | Visa katter födda efter detta datum | `2026-04-01` |
| `DB_PATH` | Sökväg till SQLite-filen | `/data/cats.db` |

## Databas

Två tabeller i SQLite:

- **`matched_cats`** - katter som matchar kriterierna, med en `notified`-flagga
- **`filtered_cats`** - katter som inte matchar (för gammalt födelsedatum eller tingade)
