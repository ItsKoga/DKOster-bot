# Simuliert ein komplettes Oster-Event mit den Werten aus settings.py.
# Viele User mit unterschiedlicher Aktivität und Taktik spielen mehrere Tage,
# am Ende wird das Leaderboard und eine Auswertung je Taktik angezeigt.
#
# Nutzung: python3 test_settings.py [--users 100] [--seed 1] [--runs 1]
# Die Event-Dauer kommt aus EVENT_START / EVENT_END in settings.py.

import argparse
import random
import statistics
from collections import defaultdict
from datetime import datetime, timedelta

import settings


ACTIVITIES = {
    # name: (Anteil der User, Chance pro Stunde online zu sein, Chance pro Minute aktiv zu sein wenn online)
    "Gelegenheit": (0.4, 0.15, 0.4),
    "Normal": (0.4, 0.35, 0.6),
    "Hardcore": (0.2, 0.8, 0.95),
}

TACTICS = ["Sammler", "Bäcker", "Werfer", "Kämpfer", "Sparer", "Gemischt", "Spätstarter"]

# Chance, einem Gruppenkampf beizutreten
GROUP_FIGHT_JOIN_CHANCE = {"Kämpfer": 0.8, "Gemischt": 0.4}
GROUP_FIGHT_JOIN_CHANCE_DEFAULT = 0.1
# Chance pro aktiver Minute, dass ein Kämpfer einen Gruppenkampf startet
GROUP_FIGHT_START_CHANCE = 0.01


class User:
    def __init__(self, index, activity, tactic, rng):
        self.name = f"User{index:03d}"
        self.activity = activity
        self.tactic = tactic
        self.chocolate_eggs = 0
        self.cakes = 0
        self.cooked = []      # Zeitstempel der gekochten Eier
        self.uncooked = []    # Zeitstempel der rohen Eier
        self.egg_talisman = 0
        self.rabbit_foot_count = 0
        self.rabbit_foot_auto = tactic != "Sparer" and (tactic != "Gemischt" or rng.random() < 0.5)
        self.tickets = 0
        self.next_collect = 0
        self.last_hit = -10**9
        self.throw_ready = 0  # Cooldown nach eigenem Treffer
        self.online = False
        self.stats = defaultdict(int)

    @property
    def points(self):
        return self.chocolate_eggs + self.cakes * settings.CAKE_POINTS

    def remove_rotten(self, now):
        fresh = [ts for ts in self.uncooked if ts > now - settings.UNCOOKED_ROT_SECONDS]
        self.stats["rotten_uncooked"] += len(self.uncooked) - len(fresh)
        self.uncooked = fresh
        fresh = [ts for ts in self.cooked if ts > now - settings.COOKED_ROT_SECONDS]
        self.stats["rotten_cooked"] += len(self.cooked) - len(fresh)
        self.cooked = fresh

    def talisman_direction(self, rng):
        # 1 = mehr Ostereier, 2 = mehr rohe Eier (wie /talisman)
        if self.tactic == "Kämpfer":
            return 1
        if self.tactic == "Gemischt":
            return rng.choice([1, 2])
        return 2


# ----------------------------
# Spielregeln (nachgebaut aus system.py / cogs/game.py)
# ----------------------------

def gen_nest(user, rabbit_foot, rng):
    cooked = settings.COOKED_EGG_MISS_CHANCE.get(user.egg_talisman, settings.COOKED_EGG_MISS_CHANCE[0])
    probabilities = (cooked, round(settings.EGG_MISS_CHANCE_TOTAL - cooked, 3))
    multiplier = settings.RABBIT_FOOT_MULTIPLIER if rabbit_foot else 1
    nest_type = rng.choices(list(settings.NEST_TYPE_WEIGHTS), weights=list(settings.NEST_TYPE_WEIGHTS.values()))[0]
    nest = {"type": nest_type, "chocolate": 0, "cooked": 0, "uncooked": 0, "talisman": 0, "rabbit_foot": 0, "cakes": 0}
    if nest_type == "empty":
        return nest
    content = settings.NORMAL_NEST if nest_type == "normal" else settings.SPECIAL_NEST
    nest["chocolate"] = rng.randint(*content["chocolate"]) * multiplier
    nest["cooked"] = 0 if rng.random() < probabilities[0] else rng.randint(*content["cooked"]) * multiplier
    nest["uncooked"] = 0 if rng.random() < probabilities[1] else rng.randint(*content["uncooked"]) * multiplier
    if nest_type == "special":
        nest["talisman"] = 1 if user.egg_talisman == 0 and rng.random() <= settings.TALISMAN_DROP_CHANCE else 0
        nest["rabbit_foot"] = 1 * multiplier if rng.random() <= settings.RABBIT_FOOT_DROP_CHANCE else 0
        nest["cakes"] = 1 * multiplier if rng.random() <= settings.CAKE_DROP_CHANCE else 0
    return nest


def collect(user, now, rng):
    use_rabbit_foot = user.rabbit_foot_auto and user.rabbit_foot_count > 0
    while True:
        nests = [gen_nest(user, use_rabbit_foot, rng) for _ in range(5)]
        if sum(1 for n in nests if n["type"] == "empty") <= settings.MAX_EMPTY_NESTS:
            break
    nest = rng.choice(nests)

    if use_rabbit_foot:
        user.rabbit_foot_count -= 1
        user.stats["rabbit_feet_used"] += 1
    user.chocolate_eggs += nest["chocolate"]
    user.cooked += [now] * nest["cooked"]
    user.uncooked += [now] * nest["uncooked"]
    user.cakes += nest["cakes"]
    user.rabbit_foot_count += nest["rabbit_foot"]
    if nest["talisman"]:
        user.egg_talisman = user.talisman_direction(rng)

    user.stats["collects"] += 1
    user.stats["found_chocolate"] += nest["chocolate"]
    user.stats["found_cooked"] += nest["cooked"]
    user.stats["found_uncooked"] += nest["uncooked"]
    user.stats["found_cakes"] += nest["cakes"]
    user.next_collect = now + settings.COLLECT_COOLDOWN


def can_bake(user):
    return user.chocolate_eggs >= settings.CAKE_CHOCOLATE_COST and len(user.uncooked) >= settings.CAKE_UNCOOKED_COST


def bake(user):
    user.chocolate_eggs -= settings.CAKE_CHOCOLATE_COST
    del user.uncooked[:settings.CAKE_UNCOOKED_COST]
    user.cakes += 1
    user.stats["baked"] += 1


def throw_percent(points, rng):
    for max_points, (low, high) in settings.THROW_PERCENT_TIERS:
        if max_points is None or points <= max_points:
            return rng.randint(low, high)
    low, high = settings.THROW_PERCENT_TIERS[-1][1]
    return rng.randint(low, high)


def throw(thrower, defender, now, rng, totals):
    thrower.uncooked.pop(0)
    thrower.stats["throws"] += 1
    totals["throws"] += 1
    if rng.random() >= settings.THROW_SUCCESS_CHANCE:
        return
    percent = throw_percent(defender.points, rng)
    reward = min(int(defender.points / 100 * percent), settings.THROW_MAX_STEAL)
    real_reward = min(reward, defender.chocolate_eggs)
    defender.chocolate_eggs -= real_reward
    thrower.chocolate_eggs += real_reward
    defender.last_hit = now
    thrower.throw_ready = now + settings.THROW_HIT_COOLDOWN
    thrower.stats["hits"] += 1
    thrower.stats["stolen"] += real_reward
    defender.stats["lost_by_throw"] += real_reward
    totals["hits"] += 1
    totals["stolen"] += real_reward


def throw_targets(thrower, users, now):
    return [u for u in users
            if u is not thrower and u.chocolate_eggs > 0
            and u.last_hit <= now - settings.THROW_PROTECTION_SECONDS]


def fight(challenger, opponent, bet, rng, totals):
    winner, loser = (challenger, opponent) if rng.random() < 0.5 else (opponent, challenger)
    loser.chocolate_eggs -= bet
    winner.chocolate_eggs += bet
    loser.cooked.pop(0)
    for u in (challenger, opponent):
        u.stats["fights"] += 1
    winner.stats["fight_wins"] += 1
    winner.stats["fight_profit"] += bet
    loser.stats["fight_profit"] -= bet
    totals["fights"] += 1


def group_fight(starter, users, rng, totals):
    bet = max(settings.GROUP_FIGHT_MIN_BET, min(settings.GROUP_FIGHT_MAX_BET, int(starter.chocolate_eggs * 0.2)))
    if starter.chocolate_eggs < bet or not starter.cooked:
        return
    players = [starter]
    for u in users:
        if u is starter or not u.online or not u.cooked or u.chocolate_eggs < bet:
            continue
        if rng.random() < GROUP_FIGHT_JOIN_CHANCE.get(u.tactic, GROUP_FIGHT_JOIN_CHANCE_DEFAULT):
            players.append(u)

    totals["group_fights_started"] += 1
    if bet * len(players) > settings.GROUP_FIGHT_MAX_POT:
        totals["group_fights_cancelled"] += 1
        return
    # Wie im Code: das gekochte Ei wird vor der Spieleranzahl-Prüfung entfernt
    for u in players:
        u.cooked.pop(0)
    if len(players) < settings.GROUP_FIGHT_MIN_PLAYERS:
        totals["group_fights_cancelled"] += 1
        return

    egg_amount = 0
    for u in players:
        u.chocolate_eggs -= bet
        u.stats["group_fight_profit"] -= bet
        u.stats["group_fights"] += 1
        egg_amount += bet
    # Gleiche Aufteilung wie in cogs/game.py
    rewards = [int(egg_amount * share) for share in settings.GROUP_FIGHT_REWARD_SPLIT]
    others = len(players) - len(rewards)
    if others > 0:
        rewards += [int(egg_amount * settings.GROUP_FIGHT_CONSOLATION_SHARE / others)] * others
    rewards[0] += egg_amount - sum(rewards)

    ranking = players[:]
    rng.shuffle(ranking)
    for u, reward in zip(ranking, rewards):
        u.chocolate_eggs += reward
        u.stats["group_fight_profit"] += reward
    ranking[0].stats["group_fight_wins"] += 1
    totals["group_fights"] += 1
    totals["group_fight_players"] += len(players)


def exchange_tickets(user, keep=0):
    amount = min(settings.TICKETS_MAX, len(user.cooked) - keep)
    if amount >= settings.TICKETS_MIN:
        del user.cooked[:amount]
        user.tickets += amount


# ----------------------------
# Verhalten pro Taktik
# ----------------------------

def act(user, users, ranking, now, is_last_day, rng, totals):
    tactic = user.tactic
    if tactic == "Gemischt":
        tactic = rng.choice(["Sammler", "Bäcker", "Werfer", "Kämpfer"])

    if user.tactic == "Sparer" and is_last_day:
        user.rabbit_foot_auto = True

    if now >= user.next_collect:
        collect(user, now, rng)

    # Spätstarter: wirft jedes rohe Ei sofort auf den aktuell Besten
    can_throw = bool(user.uncooked) and now >= user.throw_ready
    if tactic == "Spätstarter":
        if can_throw:
            targets = throw_targets(user, ranking, now)
            if targets:
                throw(user, targets[0], now, rng, totals)
    # Werfer: rohe Eier bevorzugt auf die Top-Spieler werfen
    elif tactic == "Werfer" and can_throw and rng.random() < 0.7:
        targets = throw_targets(user, ranking[:settings.LEADERBOARD_SIZE], now) or throw_targets(user, users, now)
        if targets:
            throw(user, rng.choice(targets), now, rng, totals)
    # Alle anderen werfen nur überschüssige rohe Eier, die sie nicht zum Backen brauchen
    elif tactic != "Sammler" and can_throw and len(user.uncooked) > settings.CAKE_UNCOOKED_COST and user.chocolate_eggs < settings.CAKE_CHOCOLATE_COST and rng.random() < 0.2:
        targets = throw_targets(user, users, now)
        if targets:
            throw(user, rng.choice(targets), now, rng, totals)

    if tactic != "Sammler":
        while can_bake(user):
            bake(user)

    if tactic == "Kämpfer" and user.cooked:
        if rng.random() < GROUP_FIGHT_START_CHANCE:
            group_fight(user, users, rng, totals)
        elif rng.random() < 0.1:
            bet = max(settings.FIGHT_MIN_BET, min(settings.FIGHT_MAX_BET, int(user.chocolate_eggs * 0.3)))
            if user.chocolate_eggs >= bet:
                opponents = [u for u in users if u is not user and u.online and u.cooked and u.chocolate_eggs >= bet]
                if opponents:
                    opponent = rng.choice(opponents)
                    accept_chance = 0.8 if opponent.tactic in ("Kämpfer", "Gemischt") else 0.3
                    if rng.random() < accept_chance:
                        fight(user, opponent, bet, rng, totals)
        if len(user.cooked) > 5:
            exchange_tickets(user, keep=5)
    elif user.cooked and rng.random() < 0.3:
        exchange_tickets(user)


# ----------------------------
# Simulation
# ----------------------------

def create_users(amount, rng):
    names = list(ACTIVITIES)
    weights = [ACTIVITIES[n][0] for n in names]
    return [User(i + 1, rng.choices(names, weights=weights)[0], TACTICS[i % len(TACTICS)], rng) for i in range(amount)]


def event_range():
    start = datetime.strptime(settings.EVENT_START, "%Y-%m-%d %H:%M")
    end = datetime.strptime(settings.EVENT_END, "%Y-%m-%d %H:%M")
    return start, end


def simulate(user_amount, seed):
    rng = random.Random(seed)
    users = create_users(user_amount, rng)
    totals = defaultdict(int)

    start, end = event_range()
    days = (end.date() - start.date()).days + 1
    for day in range(days):
        is_last_day = day == days - 1
        day_factor = {u.name: rng.uniform(0.6, 1.3) for u in users}
        date = start.date() + timedelta(days=day)
        for hour in range(24):
            hour_start = datetime.combine(date, datetime.min.time()) + timedelta(hours=hour)
            if settings.is_night_hour(hour) or hour_start + timedelta(hours=1) <= start or hour_start >= end:
                continue
            for u in users:
                _, online_chance, _ = ACTIVITIES[u.activity]
                u.online = rng.random() < min(1.0, online_chance * day_factor[u.name])
                if u.tactic == "Spätstarter" and not is_last_day:
                    u.online = False
            for minute in range(60):
                minute_time = hour_start + timedelta(minutes=minute)
                if minute_time < start or minute_time >= end:
                    continue
                now = int((minute_time - start).total_seconds())
                ranking = sorted(users, key=lambda u: u.points, reverse=True)
                for u in users:
                    u.remove_rotten(now)
                for u in rng.sample(users, len(users)):
                    if u.online and rng.random() < ACTIVITIES[u.activity][2]:
                        act(u, users, ranking, now, is_last_day, rng, totals)

    # Kurz vor Event-Ende tauschen alle ihre restlichen Ostereier gegen Tickets
    for u in users:
        while len(u.cooked) >= settings.TICKETS_MIN:
            exchange_tickets(u)
    return users, totals


# ----------------------------
# Ausgabe
# ----------------------------

def print_settings():
    print("=== Aktive Settings ===")
    print(f"Event: {settings.EVENT_START} - {settings.EVENT_END}, Nachtpause {settings.NIGHT_START_HOUR}:00 - {settings.NIGHT_END_HOUR}:00 Uhr, "
          f"Collect-Cooldown {settings.COLLECT_COOLDOWN}s")
    print(f"Nester: {settings.NEST_TYPE_WEIGHTS}, normal {settings.NORMAL_NEST}, special {settings.SPECIAL_NEST}")
    print(f"Drops (special): Talisman {settings.TALISMAN_DROP_CHANCE}, Hasenpfote {settings.RABBIT_FOOT_DROP_CHANCE}, Kuchen {settings.CAKE_DROP_CHANCE}")
    print(f"Kuchen: {settings.CAKE_CHOCOLATE_COST} Schokoeier + {settings.CAKE_UNCOOKED_COST} rohe Eier = {settings.CAKE_POINTS} Punkte")
    print(f"Throw: Chance {settings.THROW_SUCCESS_CHANCE}, Tiers {settings.THROW_PERCENT_TIERS}, max. {settings.THROW_MAX_STEAL} pro Treffer, "
          f"Cooldown nach Treffer {settings.THROW_HIT_COOLDOWN}s")
    print(f"Fight: {settings.FIGHT_MIN_BET}-{settings.FIGHT_MAX_BET}, Gruppe: {settings.GROUP_FIGHT_MIN_BET}-{settings.GROUP_FIGHT_MAX_BET}, "
          f"min. {settings.GROUP_FIGHT_MIN_PLAYERS} Spieler, Split {settings.GROUP_FIGHT_REWARD_SPLIT} + {settings.GROUP_FIGHT_CONSOLATION_SHARE} Trostpreis")
    print()


def print_leaderboard(users):
    ranking = sorted(users, key=lambda u: u.points, reverse=True)
    print(f"=== Leaderboard (Top {settings.LEADERBOARD_SIZE}) ===")
    print(f"{'#':>3}  {'Name':<8} {'Taktik':<12} {'Aktivität':<12} {'Punkte':>7} {'Schoko':>7} {'Kuchen':>7} {'Collects':>9} {'Tickets':>8}")
    for i, u in enumerate(ranking[:settings.LEADERBOARD_SIZE], start=1):
        print(f"{i:>3}. {u.name:<8} {u.tactic:<12} {u.activity:<12} {u.points:>7} {u.chocolate_eggs:>7} {u.cakes:>7} {u.stats['collects']:>9} {u.tickets:>8}")
    print()


def print_groups(title, groups):
    print(f"=== {title} ===")
    print(f"{'':<12} {'User':>5} {'Ø Punkte':>9} {'Median':>8} {'Max':>7} {'Ø Kuchen':>9} {'Ø Collects':>11} {'Ø Platz':>8}")
    rows = sorted(groups.items(), key=lambda item: statistics.mean(r["points"] for r in item[1]), reverse=True)
    for name, results in rows:
        points = [r["points"] for r in results]
        print(f"{name:<12} {len(results):>5} {statistics.mean(points):>9.1f} {statistics.median(points):>8.1f} {max(points):>7} "
              f"{statistics.mean(r['cakes'] for r in results):>9.1f} {statistics.mean(r['collects'] for r in results):>11.1f} "
              f"{statistics.mean(r['place'] for r in results):>8.1f}")
    print()


def print_totals(users, totals, runs):
    def per_run(value):
        return round(value / runs, 1)

    s = defaultdict(int)
    for u in users:
        for key, value in u.stats.items():
            s[key] += value
    total_points = sum(u.points for u in users)
    cake_points = sum(u.cakes for u in users) * settings.CAKE_POINTS

    print("=== Gesamt (letzter Lauf) ===" if runs == 1 else "=== Gesamt (letzter Lauf, Fights/Würfe Ø pro Lauf) ===")
    print(f"Collects: {s['collects']}  |  gefunden: {s['found_chocolate']} Schokoeier, {s['found_cooked']} Ostereier, {s['found_uncooked']} rohe Eier, {s['found_cakes']} Kuchen")
    print(f"Verfault: {s['rotten_uncooked']} rohe Eier, {s['rotten_cooked']} Ostereier  |  Hasenpfoten benutzt: {s['rabbit_feet_used']}")
    print(f"Gebacken: {s['baked']} Kuchen  |  Kuchenanteil an Punkten: {round(cake_points / total_points * 100, 1) if total_points else 0}%")
    hit_rate = round(totals['hits'] / totals['throws'] * 100, 1) if totals['throws'] else 0
    print(f"Würfe: {per_run(totals['throws'])}, Treffer: {hit_rate}%, geklaut: {per_run(totals['stolen'])} Schokoeier")
    print(f"Fights: {per_run(totals['fights'])}  |  Gruppenkämpfe: {per_run(totals['group_fights'])} von {per_run(totals['group_fights_started'])} gestartet "
          f"(Ø {round(totals['group_fight_players'] / totals['group_fights'], 1) if totals['group_fights'] else 0} Spieler)")
    print(f"Tickets: {sum(u.tickets for u in users)}  |  Punkte gesamt: {total_points}, Ø {round(total_points / len(users), 1)} pro User")


def main():
    parser = argparse.ArgumentParser(description="Simuliert das Oster-Event mit den Werten aus settings.py")
    parser.add_argument("--users", type=int, default=100, help="Anzahl simulierter User")
    parser.add_argument("--seed", type=int, default=None, help="Seed für reproduzierbare Ergebnisse")
    parser.add_argument("--runs", type=int, default=1, help="Anzahl Durchläufe für die Durchschnittstabellen")
    args = parser.parse_args()

    by_tactic = defaultdict(list)
    by_activity = defaultdict(list)
    all_totals = defaultdict(int)
    users = []
    for run in range(args.runs):
        seed = None if args.seed is None else args.seed + run
        users, totals = simulate(args.users, seed)
        for key, value in totals.items():
            all_totals[key] += value
        ranking = sorted(users, key=lambda u: u.points, reverse=True)
        for place, u in enumerate(ranking, start=1):
            result = {"points": u.points, "cakes": u.cakes, "collects": u.stats["collects"], "place": place}
            by_tactic[u.tactic].append(result)
            by_activity[u.activity].append(result)

    print_settings()
    print_leaderboard(users)
    print_groups("Nach Taktik" + (f" (Ø über {args.runs} Läufe)" if args.runs > 1 else ""), by_tactic)
    print_groups("Nach Aktivität" + (f" (Ø über {args.runs} Läufe)" if args.runs > 1 else ""), by_activity)
    print_totals(users, all_totals, args.runs)


if __name__ == "__main__":
    main()
