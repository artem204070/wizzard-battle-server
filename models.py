from datetime import datetime
# запросы ответы
from pydantic import BaseModel
from typing import Optional, List, Tuple


class Player(BaseModel):
    name: str
    hp: int = 100
    mana: int = 10
    shield: int = 0
    last_spell: Optional[str] = ""
    skip: bool = False
    negative_effect: Optional[List[Tuple[str, int]]] = []
    damage_dealt: int = 0
    spells_used: int = 0

class GameStateModel(BaseModel):
    player1: Player
    player2: Player
    current_player: str
    message: str
    game_over: bool = False
    winner: Optional[str] = None

class Spell(BaseModel):
    spell_name: str

class RoomRequest(BaseModel):
    room_name: str
    password: str
    player_name: str

class RoomInfo(BaseModel):
    message: str

class UserCreate(BaseModel):
    username: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    created_at: datetime

class PlayersStatsResponse(BaseModel):
    id: int
    user_id: int
    games_played: int
    wins: int
    losses: int
    total_damage_dealt: int
    spells_used: int
    rating: float