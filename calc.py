import random

import settings


amount = 1000 # Amount of /collects to simulate

chocolate_eggs = 0
cooked_eggs = 0
uncooked_eggs = 0
rabbit_foots = 0
found_rabbit_foots = 0
talisman = 0
found_cakes = 0

empty = 0
normal = 0
special = 0


class Gen:
    def nest(location, rabbit_foot=False):
        class Nest:
            def __init__(self, location, type, schokoei=0, gekochtesEi=0, ungekochtesEi=0, egg_talisman=0, rabbit_foot_count=0, cakes=0):
                self.location = location
                self.type = type
                self.schokoei = schokoei
                self.gekochtesEi = gekochtesEi
                self.ungekochtesEi = ungekochtesEi
                self.egg_talisman = egg_talisman
                self.rabbit_foot_count = rabbit_foot_count
                self.cakes = cakes

        cooked = settings.COOKED_EGG_MISS_CHANCE[0]
        probabilities = (cooked, round(settings.EGG_MISS_CHANCE_TOTAL - cooked, 3))# 1: gekochtes Ei, 2: ungekochtes Ei
        multiplier = settings.RABBIT_FOOT_MULTIPLIER if rabbit_foot else 1
        type = random.choices(list(settings.NEST_TYPE_WEIGHTS), weights=list(settings.NEST_TYPE_WEIGHTS.values()))[0]
        if type == "empty":
            return Nest(location=location, type="empty")
        elif type == "normal":
            return Nest(location=location, type="normal",
                                                   schokoei=random.randint(*settings.NORMAL_NEST["chocolate"]) * multiplier,
                                                   gekochtesEi=0 if random.random() < probabilities[0] else (random.randint(*settings.NORMAL_NEST["cooked"]) * multiplier),
                                                   ungekochtesEi=0 if random.random() < probabilities[1] else (random.randint(*settings.NORMAL_NEST["uncooked"]) * multiplier))
        elif type == "special":
            return Nest(location=location, type="special",
                                                   schokoei=random.randint(*settings.SPECIAL_NEST["chocolate"]) * multiplier,
                                                   gekochtesEi=0 if random.random() < probabilities[0] else (random.randint(*settings.SPECIAL_NEST["cooked"]) * multiplier),
                                                   ungekochtesEi=0 if random.random() < probabilities[1] else (random.randint(*settings.SPECIAL_NEST["uncooked"]) * multiplier),
                                                   egg_talisman=1 if True and random.random() <= settings.TALISMAN_DROP_CHANCE else 0,
                                                   rabbit_foot_count=1 * multiplier if random.random() <= settings.RABBIT_FOOT_DROP_CHANCE else 0,
                                                   cakes=1 * multiplier if random.random() <= settings.CAKE_DROP_CHANCE else 0)

for i in range(amount):
    if rabbit_foots > 0:
        choice = Gen.nest(random.choice("4"), rabbit_foot=True)
        rabbit_foots -= 1
        found_rabbit_foots += 1
    else:
        choice = Gen.nest(random.choice("4"), rabbit_foot=False)


    chocolate_eggs += choice.schokoei
    cooked_eggs += choice.gekochtesEi
    uncooked_eggs += choice.ungekochtesEi
    rabbit_foots += choice.rabbit_foot_count
    talisman += choice.egg_talisman
    found_cakes += choice.cakes

    if choice.type == "empty":
        empty += 1
    elif choice.type == "normal":
        normal += 1
    elif choice.type == "special":
        special += 1

    print(f"Collect {i+1} done")

def print_better(amountOf, name):
    print(f"{name}: {amountOf}{' '*(20-len(name)-len(str(amountOf)))}Pro /collect: {amountOf/amount}{' '*(20-len(str(round(amountOf/amount, 2))))}1 pro {round(amount/amountOf, 2) if amountOf else '-'} /collects")

print_better(chocolate_eggs, "Schokoeier")
print_better(cooked_eggs, "Gekochte Eier")
print_better(uncooked_eggs, "Ungekochte Eier")
print_better(found_rabbit_foots, "Hasenpfoten")
print_better(talisman, "Talisman")
print_better(found_cakes, "Gefundene Kuchen")
print_better(empty, "Leere Nester")
print_better(normal, "Normale Nester")
print_better(special, "Spezielle Nester")

cakes = found_cakes
for i in range(chocolate_eggs//settings.CAKE_CHOCOLATE_COST):
    if chocolate_eggs >= settings.CAKE_CHOCOLATE_COST and uncooked_eggs >= settings.CAKE_UNCOOKED_COST:
        cakes += 1
        chocolate_eggs -= settings.CAKE_CHOCOLATE_COST
        uncooked_eggs -= settings.CAKE_UNCOOKED_COST

print(f"Kuchen insgesamt: {cakes}")
print(f"Restliche Schokoeier: {chocolate_eggs}")
print(f"Restliche Ungekochte Eier: {uncooked_eggs}")

points = chocolate_eggs + cakes*settings.CAKE_POINTS
print(f"Prozentualer Anteil der Kuchen an den Punkten: {round(cakes*settings.CAKE_POINTS/points*100, 2) if points else 0}%")

    