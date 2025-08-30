from spells import apply_debuffs
from models import *
from spells import SPELLS
import random

class GameState:
    def __init__(self, player1_name: str, player2_name: str = "Ожидание..."):

        self.player1 = Player(name=player1_name, damage_dealt=0, spells_used=0)
        self.player2 = Player(name=player2_name, damage_dealt=0, spells_used=0)
        self.current_player = self.player1
        self.message = "Ожидание 2 игрока..."
        self.game_over = False
        self.winner = None

    def is_ready(self):
        return self.player2.name != "Ожидание..."

    def set_player2(self, name: str):
        self.player2.name = name
        self.message = "Игра началась"
        self.current_player = self.player1

    def turn(self):
        debuff_messages = apply_debuffs(self.current_player)

        mana_rand = random.randint(1, 3)
        if self.current_player == self.player1:
            self.player1.mana += mana_rand
            self.current_player = self.player2
        else:
            self.player2.mana += mana_rand
            self.current_player = self.player1

        if debuff_messages:
            self.message = "\n".join(debuff_messages + [self.message])

    def apply_spell(self, spell_name):
        if self.game_over or not self.is_ready():
            return self.message

        caster = self.current_player
        target = self.player2 if caster  == self.player1 else self.player1

        if caster.skip:
            caster.skip = False
            self.message = f"Игрок {caster["name"]} пропускает ход"
            self.turn()
            return

        if spell_name not in SPELLS:
            self.message = "Неизвестное заклинание"
            return self.message

        if spell_name == "Щит":
             spell_messages = SPELLS[spell_name](caster)
        else:
            spell_messages = SPELLS[spell_name](caster, target)

        self.message = spell_messages

        if target.hp <= 0:
            self.game_over = True
            self.winner = caster
            self.message = f"{caster.name} победил"

        if not self.game_over:
            self.turn()

        return self.message