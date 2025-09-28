import pgzrun
import random
from enum import Enum

# --- Game Configuration ---
WIDTH = 800
HEIGHT = 600
TITLE = "Aventura na Plataforma"

# --- Constants ---
GRAVITY = 800  # Pixels per second squared
PLAYER_SPEED = 200
JUMP_STRENGTH = 520
ANIMATION_SPEED = 0.15  # Time between animation frames

# --- Game States ---
class GameState(Enum):
    MENU = 1
    PLAYING = 2
    GAME_OVER = 3
    WIN = 4

# --- Global Variables ---
game_state = GameState.MENU
is_music_on = True

# --- Helper Classes ---
class AnimatedActor:
    """A helper class to manage sprite animation for an Actor."""
    def __init__(self, image_list, pos):
        self.actor = Actor(image_list[0], pos)
        self.images = image_list
        self.current_frame = 0
        self.animation_timer = 0

    def update_animation(self, dt):
        self.animation_timer += dt
        if self.animation_timer > ANIMATION_SPEED:
            self.animation_timer = 0
            self.current_frame = (self.current_frame + 1) % len(self.images)
            self.actor.image = self.images[self.current_frame]

class Player:
    """Manages player state, movement, and animation."""
    def __init__(self, pos):
        self.idle_anim = ['player_idle_1', 'player_idle_2']
        self.run_anim = ['player_run_1', 'player_run_2']
        self.jump_image = 'player_jump'
        
        self.animated_actor = AnimatedActor(self.idle_anim, pos)
        self.actor = self.animated_actor.actor # Shortcut
        self.vx = 0
        self.vy = 0
        self.on_ground = False
        self.direction = 1 # 1 for right, -1 for left

    def update(self, dt, platforms):
        # Horizontal movement
        if keyboard.left:
            self.vx = -PLAYER_SPEED
            self.direction = -1
        elif keyboard.right:
            self.vx = PLAYER_SPEED
            self.direction = 1
        else:
            self.vx = 0
        
        # Jumping
        if self.on_ground and keyboard.space:
            self.vy = -JUMP_STRENGTH
            self.on_ground = False
            if is_music_on:
                sounds.jump_sound.play()

        # Apply gravity
        self.vy += GRAVITY * dt
        
        # Update position
        self.actor.x += self.vx * dt
        self.actor.y += self.vy * dt
        
        # Platform collision
        self.on_ground = False
        for platform in platforms:
            if self.actor.colliderect(platform) and self.vy > 0:
                # Check if player was above the platform in the previous frame
                if self.actor.bottom - self.vy * dt <= platform.top:
                    self.actor.bottom = platform.top
                    self.vy = 0
                    self.on_ground = True
        
        # Screen boundaries
        if self.actor.left < 0:
            self.actor.left = 0
        if self.actor.right > WIDTH:
            self.actor.right = WIDTH
        
        self.update_animation(dt)

    def update_animation(self, dt):
        if not self.on_ground:
            self.actor.image = self.jump_image
        elif self.vx != 0:
            self.animated_actor.images = self.run_anim
            self.animated_actor.update_animation(dt)
        else:
            self.animated_actor.images = self.idle_anim
            self.animated_actor.update_animation(dt)
            
        # Flip image based on direction
        self.actor.flip_x = self.direction == -1

class Enemy:
    """Manages enemy state, movement, and animation."""
    def __init__(self, pos, patrol_range):
        self.walk_anim = ['enemy_walk_1', 'enemy_walk_2']
        self.animated_actor = AnimatedActor(self.walk_anim, pos)
        self.actor = self.animated_actor.actor # Shortcut
        
        self.start_x = pos[0]
        self.end_x = pos[0] + patrol_range
        self.vx = 150 # Enemy speed

    def update(self, dt):
        self.actor.x += self.vx * dt
        if self.actor.centerx > self.end_x or self.actor.centerx < self.start_x:
            self.vx *= -1
        
        self.actor.flip_x = self.vx < 0
        self.animated_actor.update_animation(dt)

# --- Game Objects (will be initialized in setup_game) ---
player = None
enemies = []
platforms = []
gem = None

# --- Menu Buttons ---
button_start = Actor('button_start', (WIDTH / 2, 250))
button_sound_on = Actor('button_sound_on', (WIDTH / 2, 320))
button_sound_off = Actor('button_sound_off', (WIDTH / 2, 320))
button_exit = Actor('button_exit', (WIDTH / 2, 390))

# --- Game Setup ---
def setup_game():
    global player, enemies, platforms, gem, game_state
    
    player = Player(pos=(100, 400))
    
    platforms = [
        Actor('platform', (x * 64, 550)) for x in range(13) # Floor
    ]
    platforms.extend([
        Actor('platform', (200, 450)),
        Actor('platform', (264, 450)),
        Actor('platform', (400, 350)),
        Actor('platform', (464, 350)),
        Actor('platform', (528, 350)),
        Actor('platform', (150, 250)),
        Actor('platform', (650, 200)),
    ])
    
    enemies = [
        Enemy(pos=(400, 322), patrol_range=120),
        Enemy(pos=(200, 522), patrol_range=200)
    ]
    
    gem = Actor('gem', (650, 170))
    game_state = GameState.PLAYING
    
    if is_music_on:
        music.play('background_music')
        music.set_volume(0.3)

# --- Main Functions (draw, update) ---
def draw():
    screen.clear()
    screen.blit('background', (0, 0))
    
    if game_state == GameState.MENU:
        screen.draw.text("Aventura na Plataforma", center=(WIDTH / 2, 150), fontsize=60, color="yellow")
        button_start.draw()
        if is_music_on:
            button_sound_on.draw()
        else:
            button_sound_off.draw()
        button_exit.draw()
        
    elif game_state == GameState.PLAYING:
        for platform in platforms:
            platform.draw()
        for enemy in enemies:
            enemy.actor.draw()
        gem.draw()
        player.actor.draw()
        
    elif game_state == GameState.GAME_OVER:
        screen.draw.text("FIM DE JOGO", center=(WIDTH / 2, 250), fontsize=80, color="red")
        screen.draw.text("Clique para tentar novamente", center=(WIDTH / 2, 320), fontsize=40, color="white")
        
    elif game_state == GameState.WIN:
        screen.draw.text("VOCÊ VENCEU!", center=(WIDTH / 2, 250), fontsize=80, color="green")
        screen.draw.text("Clique para voltar ao menu", center=(WIDTH / 2, 320), fontsize=40, color="white")

def update(dt):
    global game_state
    if game_state == GameState.PLAYING:
        player.update(dt, platforms)
        for enemy in enemies:
            enemy.update(dt)
            if player.actor.colliderect(enemy.actor):
                game_state = GameState.GAME_OVER
                music.stop()
                if is_music_on:
                    sounds.game_over_sound.play()

        if player.actor.colliderect(gem):
            game_state = GameState.WIN
            music.stop()
            
        # Check if player fell off the screen
        if player.actor.top > HEIGHT:
            game_state = GameState.GAME_OVER
            music.stop()
            if is_music_on:
                sounds.game_over_sound.play()

def on_mouse_down(pos):
    global game_state, is_music_on
    if game_state == GameState.MENU:
        if button_start.collidepoint(pos):
            setup_game()
        elif button_sound_on.collidepoint(pos):
            is_music_on = not is_music_on
        elif button_exit.collidepoint(pos):
            quit()
            
    elif game_state in [GameState.GAME_OVER, GameState.WIN]:
        game_state = GameState.MENU

# Start the game
pgzrun.go()