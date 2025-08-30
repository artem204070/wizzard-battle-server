import random

def apply_debuffs(player):
    messages = []
    new_effects = []
    for effect, turns, _ in player.negative_effect or []:
        if turns > 0:
            if "Горение" in player.negative_effect:
                player.hp -= 5
                messages.append(f"{player.name} получает 5 урона от горения")
            new_effects.append((effect, turns - 1))
    player.negative_effect = new_effects
    return messages

def cast_fire(caster, target):
    if caster.mana >= 3:
        damage = 20 - target.shield
        damage = max(0, damage)
        target.hp -= damage
        caster.damage_dealt += damage
        caster.mana -= 3
        caster.last_spell = "Огонь"
        caster.spells_used += 1
        choice = random.randint(1, 2)
        if choice == 1:
            target.negative_effect.append(("Горение", 2))
            return (f"Игрок {caster.name} использовал Огонь!\n"
                    f"Нанес {damage} урона. {target.name} горит!")
        return (f"Игрок {caster.name} использовал Огонь!\n"
                f"Нанес {damage} урона.")
    return "Недостаточно маны для Огня!"

def cast_ice(caster, target):
    if caster.mana >= 4:
        damage = 10 - target.shield
        target.hp -= max(0, damage)
        caster.damage_dealt += damage
        caster.mana -= 4
        caster.spells_used += 1
        caster.last_spell = 'Лед'
        if random.randint(1, 2) == 1:
            target.skip = True
            return (f"Игрок {caster.name} использовал лед\n"
                    f"Нанес {damage} урона и заморозил противника")
        return f'Игрок {caster.name} использовал лед!'
    return "Недостаточно маны для льда"

def cast_lightning(caster, target):
    if caster.mana >= 5:
        caster.mana -= 3
        caster.last_spell = 'Молния'
        if random.random() < 0.5:
            damage = 35 - target.shield
            target.hp -= max(0, damage)
            caster.damage_dealt += damage
            caster.spells_used += 1
            return 'Молния попала!'
        return "Молния промахнулась"
    return "Недостаточно маны для молнии"

def cast_shield(caster):
    if caster.mana >= 2:
        caster.shield += 10
        caster.mana -= 2
        caster.last_spell = 'Щит'
        caster.spells_used += 1
        return f'Игрок {caster.name} активировал щит!'
    return "Недостаточно маны для щита"

SPELLS = {
    "Огонь": cast_fire,
    "Лед": cast_ice,
    "Молния": cast_lightning,
    "Щит": cast_shield,
}