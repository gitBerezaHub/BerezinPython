import requests

WIDTH = 800
HEIGHT = 576
TITLE = 'Cat Game'

CELL = 32
GRID_W = 25
GRID_H = 18
SERVER_URL = 'http://127.0.0.1:5000'

MOVE_SPEED = 64.0      # pixels per second — one cell in 0.5 s
FRAME_INTERVAL = 0.12  # seconds per animation frame
POLL_INTERVAL = 0.5    # seconds between server polls

cats = {}
coin_pos = (0, 0)
_poll_timer = 0.0


class Cat:
    def __init__(self, username, cell_x, cell_y):
        self.username = username
        self.cell_x = cell_x
        self.cell_y = cell_y
        self.pixel_x = float(cell_x * CELL)
        self.pixel_y = float(cell_y * CELL)
        self.direction = 'down'
        self.moving = False
        self.frame = 0
        self.frame_timer = 0.0

    def set_target(self, cell_x, cell_y):
        if cell_x == self.cell_x and cell_y == self.cell_y:
            return
        dx = cell_x - self.cell_x
        dy = cell_y - self.cell_y
        if dx > 0:
            self.direction = 'right'
        elif dx < 0:
            self.direction = 'left'
        elif dy > 0:
            self.direction = 'down'
        else:
            self.direction = 'up'
        self.cell_x = cell_x
        self.cell_y = cell_y
        self.moving = True

    def update(self, dt):
        if not self.moving:
            return
        target_x = float(self.cell_x * CELL)
        target_y = float(self.cell_y * CELL)
        dx = target_x - self.pixel_x
        dy = target_y - self.pixel_y
        dist = (dx ** 2 + dy ** 2) ** 0.5
        step = MOVE_SPEED * dt
        if dist <= step:
            self.pixel_x = target_x
            self.pixel_y = target_y
            self.moving = False
            self.frame = 0
            self.frame_timer = 0.0
        else:
            ratio = step / dist
            self.pixel_x += dx * ratio
            self.pixel_y += dy * ratio
            self.frame_timer += dt
            if self.frame_timer >= FRAME_INTERVAL:
                self.frame_timer -= FRAME_INTERVAL
                self.frame = (self.frame + 1) % 4

    def draw(self):
        img = f'walk_{self.direction}/{self.frame}'
        actor = Actor(img)
        actor.topleft = (int(self.pixel_x), int(self.pixel_y))
        actor.draw()
        screen.draw.text(
            self.username,
            centerx=int(self.pixel_x) + CELL // 2,
            centery=int(self.pixel_y) - 8,
            color='white',
            fontsize=14
        )


def _fetch_state():
    global coin_pos
    try:
        resp = requests.get(f'{SERVER_URL}/api/state', timeout=1)
        data = resp.json()
        coin = data.get('coin', {})
        coin_pos = (coin.get('x', 0), coin.get('y', 0))
        for p in data.get('players', []):
            uname = p['username']
            if uname not in cats:
                cats[uname] = Cat(uname, p['cell_x'], p['cell_y'])
            else:
                cats[uname].set_target(p['cell_x'], p['cell_y'])
    except Exception:
        pass


def update(dt):
    global _poll_timer
    for cat in cats.values():
        cat.update(dt)
    _poll_timer += dt
    if _poll_timer >= POLL_INTERVAL:
        _poll_timer = 0.0
        _fetch_state()


def draw():
    screen.fill((34, 139, 34))
    cx = coin_pos[0] * CELL + CELL // 2
    cy = coin_pos[1] * CELL + CELL // 2
    screen.draw.filled_circle((cx, cy), CELL // 3, (255, 215, 0))
    for cat in cats.values():
        cat.draw()
