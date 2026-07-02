import random
import time

from flask import Flask, request, jsonify, render_template_string
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, Session

app = Flask(__name__)

engine = create_engine('sqlite:///game.db')
Base = declarative_base()

GRID_W = 25
GRID_H = 18


class Player(Base):
    __tablename__ = 'players'
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    cell_x = Column(Integer, default=0)
    cell_y = Column(Integer, default=0)
    joined_at = Column(Float, default=time.time)
    coins = Column(Integer, default=0)


Base.metadata.create_all(engine)

coin_x = random.randint(0, GRID_W - 1)
coin_y = random.randint(0, GRID_H - 1)


def _spawn_coin(occupied):
    global coin_x, coin_y
    while True:
        x = random.randint(0, GRID_W - 1)
        y = random.randint(0, GRID_H - 1)
        if (x, y) not in occupied:
            coin_x, coin_y = x, y
            return


@app.route('/api/join', methods=['POST'])
def join():
    data = request.get_json()
    username = data.get('username', '')
    with Session(engine) as session:
        player = session.query(Player).filter_by(username=username).first()
        if not player:
            occupied = {(p.cell_x, p.cell_y) for p in session.query(Player).all()}
            occupied.add((coin_x, coin_y))
            while True:
                x = random.randint(0, GRID_W - 1)
                y = random.randint(0, GRID_H - 1)
                if (x, y) not in occupied:
                    break
            player = Player(username=username, cell_x=x, cell_y=y,
                            joined_at=time.time(), coins=0)
            session.add(player)
            session.commit()
        return jsonify({'username': player.username,
                        'cell_x': player.cell_x,
                        'cell_y': player.cell_y})


@app.route('/api/move', methods=['POST'])
def move():
    data = request.get_json()
    username = data.get('username', '')
    direction = data.get('direction', '')
    deltas = {'up': (0, -1), 'down': (0, 1), 'left': (-1, 0), 'right': (1, 0)}
    dx, dy = deltas.get(direction, (0, 0))
    with Session(engine) as session:
        player = session.query(Player).filter_by(username=username).first()
        if not player:
            return jsonify({'error': 'player not found'}), 404
        new_x = player.cell_x + dx
        new_y = player.cell_y + dy
        if 0 <= new_x < GRID_W and 0 <= new_y < GRID_H:
            player.cell_x = new_x
            player.cell_y = new_y
            if new_x == coin_x and new_y == coin_y:
                player.coins += 1
                occupied = {(p.cell_x, p.cell_y) for p in session.query(Player).all()}
                _spawn_coin(occupied)
            session.commit()
        return jsonify({'cell_x': player.cell_x,
                        'cell_y': player.cell_y,
                        'coins': player.coins})


@app.route('/api/state', methods=['GET'])
def state():
    with Session(engine) as session:
        players = session.query(Player).all()
        return jsonify({
            'players': [
                {'username': p.username, 'cell_x': p.cell_x,
                 'cell_y': p.cell_y, 'coins': p.coins}
                for p in players
            ],
            'coin': {'x': coin_x, 'y': coin_y}
        })


if __name__ == '__main__':
    app.run(debug=True)
