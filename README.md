# Wegroom: proposal, price calculator and the "Pet card" bot

A commercial proposal with live demos, made for Wegroom, a dog grooming salon in Minsk (12 Mikhaila Savitskogo St, 5.0 on Yandex Maps, 166 reviews). The salon already books through YClients and has no website of its own. The demos are concepts. They were made without the business's involvement.

Live: https://guzerchuk.site/demo/wegroom/

| Path | What it is |
| --- | --- |
| `public/index.html` | Commercial proposal (КП): pains, offer, embedded demos, price, timeline |
| `public/site/` | One-page site, centred on the **price calculator**: breed search (38 breeds + "other"), size, coat, service, extras, a "from-to" price in BYN with what it depends on. "Записаться" opens their YClients, the site never books by itself |
| `public/bot/` | Web emulator of the Telegram bot with three views (owner, admin, groomer), works without a token. Plays the whole demo scenario, including a "fast-forward 6 weeks" button |
| `public/insta/` | Instagram Direct emulator: "how much for a spitz" gets a price table, a calculator link and a YClients button; anything unusual goes to the admin |
| `public/data/data.js` | Generated from `bot/config.json` (`python -m wegroom_bot.sync_public`) |
| `public/shared/pricing.js` | Calculator and breed search, the same rules as `bot/wegroom_bot/pricing.py` (a test keeps them in sync) |
| `public/tokens.css` | Shared design tokens (warm cream, apricot accent, Rubik + Nunito) |
| `public/img/` | Stock photos from Wikimedia Commons; see `img/CREDITS.txt` |
| `bot/` | The real Telegram bot "Карта питомца": Python 3.11 + aiogram 3 + SQLite, HTTP API on port 8820, pytest suite, Docker. See `bot/README.md` (Russian) |
| `DEMO_SCRIPT.md` | 2-minute demo script and questions for the owner (Russian) |

## Where to change prices

Everything lives in **one file, `bot/config.json`**: services with a price range per size, coat multipliers, extras (mats, parasite treatment), the breed list with default size, coat and grooming interval in weeks, the "price note" text and the YClients link. After editing:

```bash
cd bot && python -m wegroom_bot.sync_public   # rewrites public/data/data.js for the site and emulators
python -m pytest -q                            # checks prices, breeds and JS/Python parity
```

Price = base price for the size × coat multiplier (for services marked `"coat": true`) + extras, each bound rounded to 5 BYN. All current numbers are placeholders, marked "примерно" everywhere.

## Run

Pages (static, no build step):

```bash
cd public && python3 -m http.server 8080
```

Bot:

```bash
cd bot
python3.11 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
cp .env.example .env            # BOT_TOKEN from @BotFather, ADMIN_IDS, GROOMER_IDS
.venv/bin/python -m wegroom_bot.main --check   # dry run without a token
.venv/bin/python -m wegroom_bot.main
.venv/bin/python -m pytest -q   # fake Telegram session, no network
```

## Docker

```bash
cd bot && cp .env.example .env   # fill in the token and ids
docker compose up -d --build     # SQLite lives in the wegroom-state volume, API on 127.0.0.1:8820
```

`config.json` is mounted read-only, so prices can change without a rebuild (`docker compose restart`).

## Deploying the site for the salon

`public/site/` needs `../tokens.css`, `../img/`, `../data/data.js` and `../shared/pricing.js`. For a real launch:

1. Put `site/index.html` at the web root with `tokens.css`, `img/`, `data/`, `shared/` next to it and change the `../` paths to `./`. Remove the "Демо-версия" ribbon and the `noindex` meta, replace the stock photos with their Instagram works.
2. Set `ASK_URL` to `https://t.me/<bot name>` and `links.calculator` in `config.json` to the new domain.
3. Any static host works (nginx, GitHub Pages, Cloudflare Pages). Register a `.by` domain, add it to the Yandex Maps and Google profiles and to the Instagram bio.

The demos are deployed with `cd .. && ./deploy.sh wegroom`. The bot is not deployed: it needs a token.

Author: Dmitry Guzerchuk, [guzerchuk.site](https://guzerchuk.site), [@guzerchuk](https://t.me/guzerchuk)
