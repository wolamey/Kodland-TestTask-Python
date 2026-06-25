import pgzrun
import random
from pgzero.actor import Actor

WIDTH = 800
HEIGHT = 600
TITLE = "Forest Adventure"

MENU = "menu"
PLAYING = "playing"
GAME_OVER = "game_over"
WIN = "win"

game_state = MENU
score = 0
music_on = True
sound_on = True
game_over_reason = ""

SPEED = 3
ENEMY_SPEED = 1.5

class Hero(Actor):
    def __init__(self, pos):
        super().__init__("character_beige_idle", pos)
        
        self.animations = {
            "idle_down": ["character_beige_idle" , "character_beige_front"],
            "idle_up": ["character_beige_idle"],
            "idle_left": ["character_beige_idle"],
            "idle_right": ["character_beige_idle"],
            "walk_down": ["character_beige_walk_a", "character_beige_walk_b"],
            "walk_up": ["character_beige_walk_a", "character_beige_walk_b"],
            "walk_left": ["character_beige_walk_a", "character_beige_walk_b"],
            "walk_right": ["character_beige_walk_a", "character_beige_walk_b"],
        }
        
        self.current_anim = "idle_down"
        self.frame_index = 0
        self.anim_timer = 0
        self.direction = "down"
        
    def update(self):
        dx, dy = 0, 0
        moving = False
        
        if keyboard.W or keyboard.up:
            dy = -SPEED
            moving = True
            self.direction = "up"
            self.current_anim = "walk_up"
        if keyboard.S or keyboard.down:
            dy = SPEED
            moving = True
            self.direction = "down"
            self.current_anim = "walk_down"
        if keyboard.A or keyboard.left:
            dx = -SPEED
            moving = True
            self.direction = "left"
            self.current_anim = "walk_left"
        if keyboard.D or keyboard.right:
            dx = SPEED
            moving = True
            self.direction = "right"
            self.current_anim = "walk_right"
            
        self.x += dx
        self.y += dy
        
        self.x = max(20, min(WIDTH - 20, self.x))
        self.y = max(20, min(HEIGHT - 20, self.y))
        
        if not moving:
            self.current_anim = f"idle_{self.direction}"
        
        self.anim_timer += 1
        if self.anim_timer > 10:
            self.anim_timer = 0
            frames = self.animations.get(self.current_anim, ["character_beige_idle"])
            self.frame_index = (self.frame_index + 1) % len(frames)
            self.image = frames[self.frame_index]

class Enemy(Actor):
    def __init__(self, pos, move_area, enemy_type="slime_normal"):
        super().__init__(f"{enemy_type}_rest", pos)
        self.enemy_type = enemy_type
        
        self.animations = {
            "rest": [f"{enemy_type}_rest"],
            "walk": [f"{enemy_type}_walk_a", f"{enemy_type}_walk_b"]
        }
        
        self.current_anim = "rest"
        self.frame_index = 0
        self.anim_timer = 0
        
        self.move_area = move_area
        self.dx = random.choice([-1, 1]) * ENEMY_SPEED
        self.dy = random.choice([-1, 1]) * ENEMY_SPEED
        self.move_timer = 0
        
    def update(self):
        self.move_timer += 1
        if self.move_timer > 60:
            self.move_timer = 0
            self.dx = random.choice([-1, 0, 1]) * ENEMY_SPEED
            self.dy = random.choice([-1, 0, 1]) * ENEMY_SPEED
            if self.dx == 0 and self.dy == 0:
                self.current_anim = "rest"
            else:
                self.current_anim = "walk"
        
        self.x += self.dx
        self.y += self.dy
        
        if self.x < self.move_area[0] or self.x > self.move_area[1]:
            self.dx *= -1
            self.x += self.dx * 2
        if self.y < self.move_area[2] or self.y > self.move_area[3]:
            self.dy *= -1
            self.y += self.dy * 2
            
        if self.dx == 0 and self.dy == 0:
            self.current_anim = "rest"
        else:
            self.current_anim = "walk"
            
        self.anim_timer += 1
        if self.anim_timer > 15:
            self.anim_timer = 0
            frames = self.animations.get(self.current_anim, [f"{self.enemy_type}_rest"])
            self.frame_index = (self.frame_index + 1) % len(frames)
            self.image = frames[self.frame_index]

hero = Hero((400, 300))

enemies = [
    Enemy((150, 150), (50, 250, 50, 300), "slime_normal"),
    Enemy((650, 450), (550, 750, 350, 550), "slime_normal"),
    Enemy((150, 500), (50, 300, 400, 550), "fly"),
    Enemy((650, 150), (550, 750, 50, 250), "fly"),
]

coins = []
for _ in range(15):
    x = random.randint(50, WIDTH - 50)
    y = random.randint(50, HEIGHT - 50)
    coins.append(Actor("coin_gold", (x, y)))

def reset_game():
    global score, game_state, game_over_reason, coins
    score = 0
    game_state = PLAYING
    game_over_reason = ""
    hero.pos = (400, 300)
    for enemy in enemies:
        enemy.pos = (
            random.randint(enemy.move_area[0] + 20, enemy.move_area[1] - 20),
            random.randint(enemy.move_area[2] + 20, enemy.move_area[3] - 20)
        )
    coins.clear()
    for _ in range(15):
        x = random.randint(50, WIDTH - 50)
        y = random.randint(50, HEIGHT - 50)
        coins.append(Actor("coin_gold", (x, y)))

def toggle_music():
    global music_on
    music_on = not music_on
    if music_on:
        music.play("music")
    else:
        music.stop()

def toggle_sound():
    global sound_on
    sound_on = not sound_on

def check_collisions():
    global score, game_state, game_over_reason
    
    for coin in coins[:]:
        if hero.colliderect(coin):
            coins.remove(coin)
            score += 1
            if sound_on:
                sounds.sfx_coin.play()
    
    if len(coins) == 0:
        game_state = WIN
        game_over_reason = "You collected all coins!"
        if sound_on:
            sounds.music.play()
    
    for enemy in enemies:
        if hero.colliderect(enemy):
            game_state = GAME_OVER
            game_over_reason = "You touched an enemy!"
            if sound_on:
                sounds.sfx_hurt.play()
            break

def update():
    if game_state == PLAYING:
        hero.update()
        for enemy in enemies:
            enemy.update()
        check_collisions()

def draw():
    screen.clear()
    
    if game_state == MENU:
        draw_menu()
    elif game_state == PLAYING:
        draw_game()
    elif game_state == GAME_OVER:
        draw_game()
        draw_game_over()
    elif game_state == WIN:
        draw_game()
        draw_win()

def draw_menu():
    screen.fill((40, 40, 60))
    screen.draw.text("FOREST ADVENTURE", center=(400, 100), fontsize=60, color="white")
    screen.draw.text("START", center=(400, 200), fontsize=40, color="green")
    screen.draw.text("SOUND: ON", center=(400, 300), fontsize=40, color="yellow")
    screen.draw.text("QUIT", center=(400, 400), fontsize=40, color="red")

def draw_game():
    screen.fill((34, 139, 34))
    for coin in coins:
        coin.draw()
    for enemy in enemies:
        enemy.draw()
    hero.draw()
    screen.draw.text(f"Score: {score}", (10, 10), fontsize=30, color="white")

def draw_game_over():
    rect = Rect((250, 200), (300, 150))
    screen.draw.filled_rect(rect, (0, 0, 0, 180))
    screen.draw.text("GAME OVER", center=(400, 250), fontsize=50, color="red")
    screen.draw.text(game_over_reason, center=(400, 300), fontsize=30, color="white")
    screen.draw.text("Press SPACE to restart", center=(400, 340), fontsize=25, color="gray")

def draw_win():
    rect = Rect((250, 200), (300, 150))
    screen.draw.filled_rect(rect, (0, 0, 0, 180))
    screen.draw.text("YOU WIN!", center=(400, 250), fontsize=50, color="gold")
    screen.draw.text(game_over_reason, center=(400, 300), fontsize=30, color="white")
    screen.draw.text("Press SPACE to restart", center=(400, 340), fontsize=25, color="gray")

def on_mouse_down(pos, button):
    global game_state
    
    if button == mouse.LEFT and game_state == MENU:
        if 300 < pos[0] < 500 and 180 < pos[1] < 220:
            reset_game()
            if music_on:
                music.play("music")
        elif 300 < pos[0] < 500 and 280 < pos[1] < 320:
            toggle_music()
        elif 300 < pos[0] < 500 and 380 < pos[1] < 420:
            quit()

def on_key_down(key):
    if key == keys.SPACE and (game_state == GAME_OVER or game_state == WIN):
        reset_game()

pgzrun.go()