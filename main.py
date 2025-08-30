from typing import Dict

from fastapi import FastAPI, HTTPException, Depends, Body
from sqlalchemy.orm import Session

from auth import get_current_user
from auth import Auth
from data_base import get_db, User, PlayerStats
from models import GameStateModel, UserCreate
from game_state import GameState
from models import RoomRequest

from models import *
from game_state import GameState
from models import RoomRequest

app = FastAPI()

rooms: Dict[str, Dict[str, any]] = {}

@app.post("/join")
def join_room(data: RoomRequest, db: Session = Depends(get_db)):

    room = rooms.get(data.room_name)

    if room:
        if room["password"] != data.password:
            raise HTTPException(status_code=403, detail="Неверный пороль")
        game = room["state"]
        if game.is_ready():
            return {"message": f"Вы находитесь в комнате: {data.room_name}"}

        player1_user = db.query(User).filter(User.username != data.player_name).first()

        if player1_user:
            raise HTTPException (status_code=404, detail="Не найден игрок")

        game.set_player2(data.player_name)
        return {"message": f"подключился 2 игрок"}
    else:
        rooms[data.room_name] = {
            "password": data.password,
            "state": GameState(player1_name=data.player_name)
        }
        return {"message": "создана новая команта"}

@app.get("/state/{room_name}")
def get_state(room_name: str):
    room = rooms.get(room_name)
    game = room["state"]
    if not room:
        raise HTTPException(status_code=404, detail="Команта не найдена")

    game_state_model = GameStateModel(
        player1= game.player1,
        player2= game.player2,
        current_player=game.current_player.name,
        game_over= game.game_over,
        winner=game.winner.name if game.winner else None,
        message= game.message
    )

    return game_state_model


@app.post("/cast/{room_name}/{spell_name}")
def cast_spell(room_name: str, spell_name: str, data: dict = Body(), db: Session = Depends(get_db)):
    room = rooms.get(room_name)
    game = room["state"]
    if not room:
        raise HTTPException(status_code=404, detail="Команта не найдена")

    if not game.is_ready():
        raise HTTPException(status_code=400, detail="Игра еще  не начилась")

    if game.game_over:
        raise HTTPException(status_code=400, detail="Игра уже завершина")

    message = game.apply_spell(spell_name)

    player_name = data.get("player_name")
    if player_name != game.current_player.name:
        raise HTTPException(status_code=403, detail="Не ваш ход")

    if game.game_over:
        player1_name = game.player1.name
        player2_name = game.player2.name

        player1_user = db.query(User).filter(User.username == player1_name).first()
        player2_user = db.query(User).filter(User.username == player2_name).first()

        # проверяем что игроки найдены
        if player1_user and player2_user:
            # Делаем запросы для получения статистики игроков
            # Если статистики нет создаем
            player1_stats = db.query(PlayerStats).filter(PlayerStats.user_id == player1_user.user_id).first()

            if not player1_stats:
                player1_stats = PlayerStats(user_id=player1_user.id)
                db.add(player1_stats)

            player2_stats = db.query(PlayerStats).filter(PlayerStats.user_id == player2_user.user_id).first()

            if not player2_stats:
                player2_stats = PlayerStats(user_id=player2_user.id)
                db.add(player2_stats)

            player1_stats.games_played += 1
            player2_stats.games_played += 1
            player1_stats.total_damage_dealt += game.player1.damage_dealt
            player2_stats.total_damage_dealt += game.player2.damage_dealt
            player1_stats.spells_used += game.player1.spells_used
            player2_stats.spells_used += game.player2.spells_used

            if game.winner == game.player1:
                player1_stats.wins += 1
                player2_stats.losses += 1
                winner_stats = player1_stats
                loser_stats = player2_stats
            else:
                player2_stats.wins += 1
                player1_stats.losses += 1
                winner_stats = player2_stats
                loser_stats = player1_stats

            expected_win = 1 / (1 + 10 ** ((loser_stats.ratinf - winner_stats.rating) / 400))
            rating_change = 32 * (1 - expected_win)
            winner_stats.rating += rating_change
            loser_stats.rating -= rating_change

            db.commit()

    return {"message": message}

@app.post("/reset/{room_name}")
def reset(room_name = str):
    room = rooms.get(room_name)
    if not room:
        raise HTTPException(status_code=404, detail="Команта не найдена")

    game = room["state"]

    player1_name = game.player1.name
    player2_name = game.player2.name

    room["state"] = GameState(
        player1_name=player1_name,
        player2_name=player2_name
    )

    return {"message": "Игра сброшена."}
@app.post("/register")
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.username == user_data.username).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Пользователь с таким usernmae уже существует"
        )

    hashed_password = Auth.password_hash(user_data.password)

    user = User(
        username=user_data.username,
        password=hashed_password,
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    player_stats = PlayerStats(user_id=user.user.id)
    db.add(player_stats)
    db.commit()

    return {
        "message": "Пользователь успешно зарегистрирован"
    }

# response_model = модель ответа на запрос
@app.post("/login", response_model=UserResponse)
def login(current_user: User = Depends(get_current_user)):
    return UserResponse(
        id=current_user.id,
        username=current_user.username,
        created_at=current_user.created_at
    )


@app.post("/me", response_model=UserResponse)
def me(current_user: User = Depends(get_current_user)):
    return UserResponse(
        id=current_user.id,
        username=current_user.username,
        created_at=current_user.created_at
    )

@app.get("/stats", response_model=PlayersStatsResponse)
def get_player_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    player_stats = db.query(PlayerStats).filter(PlayerStats.user_id == current_user.id).first()

    if not player_stats:
        raise HTTPException(status_code=404, detail="Не найден players stats")

    return PlayersStatsResponse(
        id=player_stats.id,
        user_id=player_stats.user_id,
        games_played=player_stats.games_played,
        wins=player_stats.wins,
        losses=player_stats.losses,
        total_damage_dealt=player_stats.total_damage_dealt,
        spells_used=player_stats.spells_used,
        rating=player_stats.rating
    )