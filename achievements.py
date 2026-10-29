# Achievements / Meilensteine für das Oster-Event.
# Jedes Achievement wird pro User nur einmal freigeschaltet und vergibt eine Belohnung.
# progress: liefert den aktuellen Wert aus dem UserRow, None = wird nur per Event freigeschaltet (z.B. Highroller)
# reward-Keys: chocolate, uncooked, cooked, rabbit_foot, cake, talisman

import discord

import log_helper
import settings
import system

log = log_helper.create("Achievements")


ACHIEVEMENTS = [
    {
        "id": "first_collect",
        "name": "Erste Schritte",
        "emoji": "🐣",
        "description": "Führe zum ersten Mal /collect aus",
        "progress": lambda u: u.used_collect,
        "goal": 1,
        "reward": {"chocolate": 5},
    },
    {
        "id": "collector",
        "name": "Eiersucher",
        "emoji": "🧺",
        "description": "Führe 100x /collect aus",
        "progress": lambda u: u.used_collect,
        "goal": 100,
        "reward": {"talisman": 1},
    },
    {
        "id": "nest_pro",
        "name": "Nest-Profi",
        "emoji": "🪺",
        "description": "Finde 250 Nester mit Eiern",
        "progress": lambda u: u.found_nests,
        "goal": 250,
        "reward": {"rabbit_foot": 2},
    },
    {
        "id": "lucky",
        "name": "Glückspilz",
        "emoji": "🍀",
        "description": "Finde 10 Special-Nester",
        "progress": lambda u: u.special_nests_found,
        "goal": 10,
        "reward": {"cake": 1},
    },
    {
        "id": "first_hit",
        "name": "Erster Treffer",
        "emoji": "🎯",
        "description": "Triff jemanden mit /throw",
        "progress": lambda u: u.eggs_hit,
        "goal": 1,
        "reward": {"uncooked": 3},
    },
    {
        "id": "target",
        "name": "Zielscheibe",
        "emoji": "🥚",
        "description": "Werde 25x mit einem Ei getroffen",
        "progress": lambda u: u.eggs_hit_at,
        "goal": 25,
        "reward": {"rabbit_foot": 1},
    },
    {
        "id": "thrower",
        "name": "Dauerwerfer",
        "emoji": "💪",
        "description": "Wirf 200 Eier mit /throw",
        "progress": lambda u: u.eggs_throwen,
        "goal": 200,
        "reward": {"cake": 1},
    },
    {
        "id": "gladiator",
        "name": "Gladiator",
        "emoji": "⚔️",
        "description": "Gewinne 25 Duelle mit /fight",
        "progress": lambda u: u.fights_won,
        "goal": 25,
        "reward": {"cake": 1},
    },
    {
        "id": "highroller",
        "name": "Highroller",
        "emoji": "🎰",
        "description": f"Gewinne ein Duell mit dem maximalen Einsatz ({settings.FIGHT_MAX_BET})",
        "progress": None,
        "goal": 1,
        "reward": {"chocolate": 20},
    },
    {
        "id": "baker",
        "name": "Bäckermeister",
        "emoji": "🎂",
        "description": "Backe 10 Kuchen mit /bake",
        "progress": lambda u: u.cakes_baked,
        "goal": 10,
        "reward": {"rabbit_foot": 1},
    },
    {
        "id": "millionaire",
        "name": "Schoko-Millionär",
        "emoji": "💰",
        "description": "Erreiche 1.000 Punkte",
        "progress": lambda u: u.points,
        "goal": 1000,
        "reward": {"cake": 1},
    },
    {
        "id": "lottery",
        "name": "Losglück",
        "emoji": "🎟️",
        "description": "Tausche 50 Tickets ein",
        "progress": lambda u: u.tickets,
        "goal": 50,
        "reward": {"cake": 1},
    },
]

ACHIEVEMENTS_BY_ID = {a["id"]: a for a in ACHIEVEMENTS}


def unlocked_ids(user):
    return [a for a in user.achievements.split(",") if a]


def reward_text(reward):
    parts = []
    if reward.get("chocolate"):
        parts.append(f"{reward['chocolate']}x <:Schoko_Ei:1221556659030196284>")
    if reward.get("uncooked"):
        parts.append(f"{reward['uncooked']}x :egg:")
    if reward.get("cooked"):
        parts.append(f"{reward['cooked']}x <:osterei:962802014226640996>")
    if reward.get("rabbit_foot"):
        parts.append(f"{reward['rabbit_foot']}x Hasenpfote")
    if reward.get("cake"):
        parts.append(f"{reward['cake']}x :cake:")
    if reward.get("talisman"):
        parts.append("Eier Talisman (oder 1x Hasenpfote, falls schon vorhanden)")
    return ", ".join(parts)


async def give_reward(user_id, reward):
    await system.Add.multiple_eggs(user_id, "Schokoei", reward.get("chocolate", 0))
    await system.Add.multiple_eggs(user_id, "uncooked", reward.get("uncooked", 0))
    await system.Add.multiple_eggs(user_id, "cooked", reward.get("cooked", 0))
    rabbit_feet = reward.get("rabbit_foot", 0)
    if reward.get("talisman"):
        if await system.Get.talisman_check(user_id):
            await system.Update.user_egg_talisman(user_id, 1)
        else:
            rabbit_feet += 1
    for _ in range(rabbit_feet):
        await system.Update.user_add_one_rabbit_foot_count(user_id)
    for _ in range(reward.get("cake", 0)):
        await system.Add.cake(user_id, nested=True)
    await system.Get.points(user_id)


async def unlock(user_id, achievement_id):
    """Schaltet ein Achievement frei und vergibt die Belohnung. Gibt None zurück, wenn es schon freigeschaltet war."""
    achievement = ACHIEVEMENTS_BY_ID[achievement_id]
    if not await system.Update.user_add_achievement(user_id, achievement_id):
        return None
    await give_reward(user_id, achievement["reward"])
    log(f"{user_id} hat das Achievement {achievement['name']} freigeschaltet!", "SUCCESS")
    return achievement


async def check(user_id):
    """Prüft alle Achievements mit Fortschritt und schaltet erreichte frei."""
    await system.Get.points(user_id)
    u = await system.Get.user(user_id)
    unlocked = []
    for achievement in ACHIEVEMENTS:
        if achievement["progress"] is None or achievement["id"] in unlocked_ids(u):
            continue
        if achievement["progress"](u) >= achievement["goal"]:
            result = await unlock(user_id, achievement["id"])
            if result:
                unlocked.append(result)
    return unlocked


async def check_and_notify(channel, user_id, extra=None):
    """Prüft die Achievements eines Users (plus event-basierte IDs in extra) und meldet neue im Channel."""
    try:
        unlocked = await check(user_id)
        for achievement_id in extra or []:
            result = await unlock(user_id, achievement_id)
            if result:
                unlocked.append(result)

        for achievement in unlocked:
            embed = discord.Embed(title="🏆 Achievement freigeschaltet!", description=f"<@{user_id}> hat **{achievement['emoji']} {achievement['name']}** freigeschaltet!\n\
*{achievement['description']}*\n\n\
Belohnung: {reward_text(achievement['reward'])}", color=0xec6726)
            embed.set_footer(text=f"Made by ItsKoga ❤")
            await channel.send(f"<@{user_id}>", embed=embed)
    except Exception as error:
        log(f"Fehler beim Prüfen der Achievements von {user_id}: {error}", "ERROR")
