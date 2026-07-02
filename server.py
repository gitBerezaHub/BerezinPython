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
    global coin_x, coin_y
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


_LEADERBOARD_HTML = '''<!DOCTYPE html>
<html><head><title>Leaderboard</title>
<style>
  body { font-family: sans-serif; max-width: 600px; margin: 40px auto; }
  table { width: 100%; border-collapse: collapse; }
  th, td { padding: 8px 12px; border: 1px solid #ccc; text-align: left; }
  th { background: #f0f0f0; }
</style></head>
<body>
<h1>&#127942; Leaderboard</h1>
<table>
  <tr><th>Player</th><th>Time in game</th><th>Coins</th></tr>
  {% for p in players %}
  <tr><td>{{ p.username }}</td><td>{{ p.duration }}</td><td>{{ p.coins }}</td></tr>
  {% endfor %}
</table>
</body></html>'''

_ABOUT_HTML = '''<!DOCTYPE html>
<html><head><title>About</title>
<style>body { font-family: sans-serif; max-width: 600px; margin: 40px auto; }</style>
</head>
<body>
<h1>My AI Experience &amp; Skills</h1>
<p>My experience with AI is focused on using it as a daily development tool:</p>
<ul>
  <li><strong>AI-assisted development</strong> — using AI coding assistants to write, review and debug code</li>
  <li><strong>Prompt engineering</strong> — writing clear, structured prompts to get reliable results from LLMs</li>
  <li><strong>Project configuration</strong> — setting up CLAUDE.md and similar instruction files so AI assistants follow project conventions</li>
  <li><strong>Working with multiple models</strong> — comparing and using ChatGPT, DeepSeek and Perplexity for different tasks</li>
</ul>
</body></html>'''


@app.route('/leaderboard')
def leaderboard():
    now = time.time()
    with Session(engine) as session:
        players = session.query(Player).order_by(Player.coins.desc()).all()
        data = []
        for p in players:
            secs = int(now - p.joined_at)
            mins, s = divmod(secs, 60)
            data.append({'username': p.username,
                         'duration': f'{mins}m {s}s',
                         'coins': p.coins})
    return render_template_string(_LEADERBOARD_HTML, players=data)


@app.route('/about')
def about():
    return render_template_string(_ABOUT_HTML)


if __name__ == '__main__':
    app.run(debug=True)
