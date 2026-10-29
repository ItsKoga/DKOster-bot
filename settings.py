# Zentrale Einstellungen für das Oster-Event.
# Hier können alle Chancen, Prozentsätze, Mengen, Ranges, Cooldowns und Limits angepasst werden.
# Ranges sind immer (min, max) inklusive, Chancen sind Werte zwischen 0 und 1.


# ----------------------------
# Event-Zeit
# ----------------------------
# Format "JJJJ-MM-TT HH:MM", Zeitzone = EVENT_TIMEZONE aus der .env (Standard Europe/Berlin)
EVENT_START = "2027-03-26 06:00"  # Ab hier ist das Event aktiv
EVENT_END = "2027-03-29 22:00"    # Ab hier ist das Event zu Ende

# Nachtpause, gilt jeden Tag zwischen Start und Ende (darf auch über Mitternacht gehen, z.B. 22 bis 6)
NIGHT_START_HOUR = 0   # Ab dieser Stunde ist Nachtpause
NIGHT_END_HOUR = 6     # Ab dieser Stunde sind die Commands wieder nutzbar


def is_night_hour(hour):
    if NIGHT_START_HOUR <= NIGHT_END_HOUR:
        return NIGHT_START_HOUR <= hour < NIGHT_END_HOUR
    return hour >= NIGHT_START_HOUR or hour < NIGHT_END_HOUR


# ----------------------------
# Verifizierung (Combi API Cache)
# ----------------------------
VERIFIED_CACHE_SECONDS = 3600     # So lange bleibt ein verifizierter User im Cache (1h)
UNVERIFIED_CACHE_SECONDS = 300    # So lange bleibt ein nicht verifizierter User im Cache (5 Min.)


# ----------------------------
# /collect
# ----------------------------
COLLECT_COOLDOWN = 120          # Sekunden zwischen zwei /collect
COLLECT_VIEW_TIMEOUT = 60       # Sekunden, um ein Nest auszuwählen
MAX_EMPTY_NESTS = 2             # Maximal so viele leere Nester pro Suche

# Gewichtung der Nest-Typen
NEST_TYPE_WEIGHTS = {
    "empty": 0.25,
    "normal": 0.7,
    "special": 0.05,
}

# Inhalt eines normalen Nests (Anzahl, falls das Ei im Nest ist)
NORMAL_NEST = {
    "chocolate": (1, 10),
    "cooked": (1, 2),
    "uncooked": (1, 2),
}

# Inhalt eines Special Nests
SPECIAL_NEST = {
    "chocolate": (5, 15),
    "cooked": (2, 4),
    "uncooked": (2, 4),
}

# Drop-Chancen im Special Nest
TALISMAN_DROP_CHANCE = 0.27     # nur wenn der User noch keinen Talisman hat
RABBIT_FOOT_DROP_CHANCE = 0.395
CAKE_DROP_CHANCE = 0.5

# Hasenpfote: Multiplikator für alle Eier, Hasenpfoten und Kuchen einer Suche
RABBIT_FOOT_MULTIPLIER = 2


# ----------------------------
# Ei-Wahrscheinlichkeiten / Talisman
# ----------------------------
# Chance, dass KEIN gekochtes Ei im Nest ist, je nach Talisman
# (0 = kein Talisman, 1 = Talisman auf Ostereier, 2 = Talisman auf rohe Eier)
COOKED_EGG_MISS_CHANCE = {
    0: 0.577,
    1: 0.477,
    2: 0.677,
}
# Chance, dass KEIN rohes Ei im Nest ist = EGG_MISS_CHANCE_TOTAL - COOKED_EGG_MISS_CHANCE
EGG_MISS_CHANCE_TOTAL = 0.873


# ----------------------------
# Verfaulen
# ----------------------------
UNCOOKED_ROT_SECONDS = 3600     # Rohe Eier
COOKED_ROT_SECONDS = 86400      # Gekochte Eier


# ----------------------------
# /throw
# ----------------------------
THROW_SUCCESS_CHANCE = 0.4
THROW_PROTECTION_SECONDS = 300  # So lange kann ein getroffener User nicht erneut abgeworfen werden
THROW_HIT_COOLDOWN = 180        # So lange muss der Werfer nach einem Treffer warten, bis er wieder werfen kann
THROW_MAX_STEAL = 45            # Maximal so viele Schokoeier pro Treffer

# Prozent der Punkte des Getroffenen, die geklaut werden, abhängig von dessen Punkten
# (bis_punkte, (min_prozent, max_prozent)), None = alles darüber
THROW_PERCENT_TIERS = [
    (30, (10, 25)),
    (150, (4, 10)),
    (None, (1, 4)),
]


# ----------------------------
# /fight
# ----------------------------
FIGHT_MIN_BET = 1
FIGHT_MAX_BET = 100
FIGHT_TEXT_DELAY = 4            # Sekunden zwischen den Kampf-Nachrichten


# ----------------------------
# /group_fight
# ----------------------------
GROUP_FIGHT_MIN_BET = 4
GROUP_FIGHT_MAX_BET = 150
GROUP_FIGHT_MAX_POT = 2000      # Maximaler Gesamteinsatz
GROUP_FIGHT_MIN_PLAYERS = 3
GROUP_FIGHT_JOIN_TIMEOUT = 60   # Sekunden zum Beitreten
GROUP_FIGHT_TEXT_DELAY = 5      # Sekunden zwischen den Kampf-Nachrichten
GROUP_FIGHT_REWARD_SPLIT = (0.5, 0.25, 0.15)  # Platz 1, 2, 3
GROUP_FIGHT_CONSOLATION_SHARE = 0.1  # Wird unter allen ab Platz 4 aufgeteilt (Split + Trostpreis darf max. 1 sein)
GROUP_FIGHT_RESET_CODE = 4444   # Einsatz, mit dem der Owner einen hängenden Gruppenkampf zurücksetzt


# ----------------------------
# /bake & Punkte
# ----------------------------
CAKE_CHOCOLATE_COST = 10
CAKE_UNCOOKED_COST = 3
CAKE_POINTS = 12                # Punkte pro Kuchen (ein Schokoei = 1 Punkt)


# ----------------------------
# /tickets
# ----------------------------
TICKETS_MIN = 1
TICKETS_MAX = 25


# ----------------------------
# Sonstiges
# ----------------------------
SYSTEM_USER_ID = 111111111111111111  # Interner User, der den Gruppenkampf-Pot hält
LEADERBOARD_SIZE = 10
SAVE_INTERVAL_MINUTES = 1       # Wie oft der Cache in die DB geschrieben wird
