# 🥚 DKOster-bot

The Discord bot behind the yearly Easter event of the [Drachen Kult](https://drachenkult.com) community. Players search nests, steal chocolate eggs by throwing raw ones, bet on egg fights and have their grandma bake cakes to keep their points safe. Whoever has the most points at the end wins.

Running since 2024. The bot speaks German.

## How it works

| Item | Where from | What for |
| --- | --- | --- |
| 🍫 Chocolate egg | Nests, throws, fights, achievements | 1 point each, but can be stolen |
| 🥚 Raw egg | Nests, achievements | Throw at others or bake with it. Rots after 1 hour |
| 🎨 Cooked egg | Nests | Needed for fights and raffle tickets. Rots after 1 day |
| 🍰 Cake | Baking, special nests, achievements | 12 points, can't be stolen |
| 🐇 Rabbit's foot | Special nests, achievements | Doubles the eggs, rabbit's feet and cakes of a search |
| 🧿 Talisman | Special nests, achievements | Raises the chance for raw or cooked eggs, your choice |

There are also 12 achievements with rewards, a nightly break from midnight to 6 am and a raffle at the end of the event.

## Commands

| Command | What it does |
| --- | --- |
| `/collect` | Search a nest for eggs (every 2 minutes) |
| `/throw` | Throw a raw egg at someone and steal chocolate eggs if you hit |
| `/fight` | Challenge someone to an egg fight for 1–100 chocolate eggs |
| `/group_fight` | Start a group fight for at least 3 players |
| `/bake` | Turn 10 chocolate eggs and 3 raw eggs into a cake |
| `/tickets` | Trade cooked eggs for raffle tickets |
| `/talisman` | Choose which egg type your talisman favors |
| `/hasepfote` | Turn automatic use of rabbit's feet on or off |
| `/stats`, `/leaderboard`, `/achievements` | Your progress and the top 10 |
| `/notify` | Turn the reminder for the next search on or off |
| `/info` | Explains the game inside Discord |

## Setup

You need Python 3 and a [Discord application](https://discord.com/developers/applications) with all **privileged gateway intents** enabled.

```bash
git clone https://github.com/ItsKoga/DKOster-bot.git
cd DKOster-bot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.template .env
python main.py
```

Fill in `.env` before you start the bot:

| Variable | Description |
| --- | --- |
| `TOKEN` | Token of your Discord bot (required) |
| `COMBI_API_KEY` | Drachen Kult only, leave it empty (see below) |
| `OWNER_ID` | Discord ID of the owner, who can reset a stuck group fight |
| `DEBUG_MODE` | `true` turns off the verification. **Required outside of Drachen Kult** |
| `LOG_DEBUG` | `false` hides debug messages in the log |
| `EVENT_TIMEZONE` | Optional, defaults to `Europe/Berlin` |

The SQLite database `data.db` is created on first start.

> [!IMPORTANT]
> **Running the bot on another server?** The Combi API checks whether a player is verified before they can use `/collect`. It is exclusive to Drachen Kult, so you can't get a key for it. Turn the check off by setting `DEBUG_MODE = true` in your `.env`, otherwise `/collect` won't work.
>
> Custom emojis and two channel links are also hardcoded in `cogs/` and need to be replaced.

## Balancing

Everything that can be tuned lives in [`settings.py`](settings.py): event dates, drop chances, cooldowns, bets and rewards. The game commands only work between `EVENT_START` and `EVENT_END`, so set those first.

Two scripts help to test changes without Discord:

```bash
python calc.py                      # simulates 1000 searches
python test_settings.py --users 100 # simulates a whole event with different play styles
```

After the event, `python global_stats.py` prints an evaluation of the database.

## Built with

Python · [py-cord](https://github.com/Pycord-Development/pycord) · SQLite (aiosqlite) with an in-memory cache

## License

[ItsKoga Attribution License](LICENSE). You may use and change the bot, as long as every embed it sends keeps the footer "Made by ItsKoga ❤" and the license notice stays included.
