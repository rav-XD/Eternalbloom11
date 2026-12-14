# ============================================================
#                    ETERNAL BLOOM
#               A PROCEDURAL DREAM WORLD
#
#                       PART 1/25
#                     THE CORE ENGINE
# ============================================================

import pygame
import math
import random
import os
import sys
import json
import time

from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional, Any


# ============================================================
#                    INITIALISATION
# ============================================================

pygame.init()
pygame.font.init()

try:
    pygame.mixer.init()
except pygame.error:
    pass


# ============================================================
#                    PROJECT DIRECTORIES
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

ASSET_DIR = BASE_DIR / "assets"
IMAGE_DIR = ASSET_DIR / "images"
AUDIO_DIR = ASSET_DIR / "audio"
FONT_DIR = ASSET_DIR / "fonts"
BACKGROUND_DIR = ASSET_DIR / "backgrounds"

for directory in (
    ASSET_DIR,
    IMAGE_DIR,
    AUDIO_DIR,
    FONT_DIR,
    BACKGROUND_DIR
):
    directory.mkdir(parents=True, exist_ok=True)


# ============================================================
#                    GAME CONFIGURATION
# ============================================================

@dataclass
class GameConfig:

    WIDTH: int = 1280
    HEIGHT: int = 800

    FPS: int = 60

    TITLE: str = "Eternal Bloom"

    FULLSCREEN: bool = False
    VSYNC: bool = True

    BACKGROUND_COLOR: tuple = (8, 7, 24)

    ENABLE_PARTICLES: bool = True
    ENABLE_GLOW: bool = True
    ENABLE_CAMERA: bool = True

    MASTER_VOLUME: float = 0.75
    MUSIC_VOLUME: float = 0.55

    DEBUG_MODE: bool = False


CONFIG = GameConfig()


# ============================================================
#                    COLOUR PALETTE
# ============================================================

class Palette:

    VOID = (7, 6, 22)

    NIGHT = (13, 10, 35)

    DEEP_PURPLE = (35, 20, 65)

    PURPLE = (130, 90, 220)

    LAVENDER = (190, 160, 255)

    PINK = (255, 145, 205)

    ROSE = (220, 100, 155)

    GOLD = (255, 220, 155)

    MOONLIGHT = (235, 225, 255)

    WHITE = (255, 250, 255)

    SKY_BLUE = (100, 160, 220)

    CYAN = (115, 225, 235)

    MINT = (120, 225, 175)

    GRASS = (55, 120, 85)


# ============================================================
#                    WINDOW CREATION
# ============================================================

def create_window():

    flags = pygame.DOUBLEBUF

    if CONFIG.FULLSCREEN:
        flags |= pygame.FULLSCREEN

    window = pygame.display.set_mode(
        (CONFIG.WIDTH, CONFIG.HEIGHT),
        flags,
        vsync=int(CONFIG.VSYNC)
    )

    pygame.display.set_caption(CONFIG.TITLE)

    return window


SCREEN = create_window()

WIDTH = CONFIG.WIDTH
HEIGHT = CONFIG.HEIGHT

CENTER_X = WIDTH // 2
CENTER_Y = HEIGHT // 2


# ============================================================
#                    GAME CLOCK
# ============================================================

class GameClock:

    def __init__(self, target_fps):

        self.clock = pygame.time.Clock()

        self.target_fps = target_fps

        self.delta_time = 0.0

        self.elapsed_time = 0.0

        self.frame_count = 0

        self.current_fps = 0

    def tick(self):

        milliseconds = self.clock.tick(
            self.target_fps
        )

        self.delta_time = min(
            milliseconds / 1000.0,
            0.05
        )

        self.elapsed_time += self.delta_time

        self.frame_count += 1

        self.current_fps = self.clock.get_fps()

        return self.delta_time


GAME_CLOCK = GameClock(CONFIG.FPS)


# ============================================================
#                    ASSET MANAGER
# ============================================================

class AssetManager:

    def __init__(self):

        self.images = {}

        self.sounds = {}

        self.fonts = {}

        self.missing_assets = []

    def load_image(
        self,
        name,
        path,
        alpha=True,
        scale=None
    ):

        if name in self.images:
            return self.images[name]

        try:

            image = pygame.image.load(
                str(path)
            )

            if alpha:
                image = image.convert_alpha()
            else:
                image = image.convert()

            if scale:
                image = pygame.transform.smoothscale(
                    image,
                    scale
                )

            self.images[name] = image

            return image

        except (pygame.error, FileNotFoundError):

            self.missing_assets.append(str(path))

            return None

    def load_sound(self, name, path):

        if name in self.sounds:
            return self.sounds[name]

        try:

            sound = pygame.mixer.Sound(str(path))

            sound.set_volume(
                CONFIG.SFX_VOLUME
                if hasattr(CONFIG, "SFX_VOLUME")
                else 0.65
            )

            self.sounds[name] = sound

            return sound

        except (pygame.error, FileNotFoundError):

            self.missing_assets.append(str(path))

            return None

    def load_font(self, name, size, path=None):

        key = (name, size)

        if key in self.fonts:
            return self.fonts[key]

        try:

            if path and Path(path).exists():

                font = pygame.font.Font(
                    str(path),
                    size
                )

            else:

                font = pygame.font.SysFont(
                    "georgia",
                    size
                )

            self.fonts[key] = font

            return font

        except pygame.error:

            return pygame.font.Font(None, size)


ASSETS = AssetManager()


# ============================================================
#                    FONT REGISTRY
# ============================================================

class Fonts:

    TITLE = ASSETS.load_font(
        "title",
        58
    )

    HEADING = ASSETS.load_font(
        "heading",
        36
    )

    BODY = ASSETS.load_font(
        "body",
        24
    )

    SMALL = ASSETS.load_font(
        "small",
        16
    )

    TINY = ASSETS.load_font(
        "tiny",
        12
    )


# ============================================================
#                    RENDERING UTILITIES
# ============================================================

class Renderer:

    def __init__(self, surface):

        self.surface = surface

        self.width = surface.get_width()

        self.height = surface.get_height()

        self.overlay = pygame.Surface(
            (self.width, self.height),
            pygame.SRCALPHA
        )

    def clear(self, colour=Palette.VOID):

        self.surface.fill(colour)

    def text(
        self,
        message,
        font,
        colour,
        position,
        centered=False
    ):

        rendered = font.render(
            str(message),
            True,
            colour
        )

        rect = rendered.get_rect()

        if centered:
            rect.center = position
        else:
            rect.topleft = position

        self.surface.blit(
            rendered,
            rect
        )

        return rect

    def rectangle(
        self,
        colour,
        rect,
        radius=0,
        width=0
    ):

        pygame.draw.rect(
            self.surface,
            colour,
            rect,
            width,
            border_radius=radius
        )

    def circle(
        self,
        colour,
        position,
        radius,
        width=0
    ):

        pygame.draw.circle(
            self.surface,
            colour,
            position,
            radius,
            width
        )

    def line(
        self,
        colour,
        start,
        end,
        thickness=1
    ):

        pygame.draw.line(
            self.surface,
            colour,
            start,
            end,
            thickness
        )

    def fade(self, alpha, colour=(0, 0, 0)):

        self.overlay.fill((*colour, alpha))

        self.surface.blit(
            self.overlay,
            (0, 0)
        )


RENDERER = Renderer(SCREEN)


# ============================================================
#                    INPUT MANAGER
# ============================================================

class InputManager:

    def __init__(self):

        self.keys = pygame.key.get_pressed()

        self.mouse_position = (0, 0)

        self.mouse_buttons = (False, False, False)

        self.quit_requested = False

        self.just_pressed = set()

        self.just_released = set()

        self.mouse_clicked = False

    def update(self, events):

        self.just_pressed.clear()

        self.just_released.clear()

        self.mouse_clicked = False

        for event in events:

            if event.type == pygame.QUIT:

                self.quit_requested = True

            elif event.type == pygame.KEYDOWN:

                self.just_pressed.add(
                    event.key
                )

            elif event.type == pygame.KEYUP:

                self.just_released.add(
                    event.key
                )

            elif event.type == pygame.MOUSEBUTTONDOWN:

                self.mouse_clicked = True

        self.keys = pygame.key.get_pressed()

        self.mouse_position = pygame.mouse.get_pos()

        self.mouse_buttons = pygame.mouse.get_pressed()

    def pressed(self, key):

        return key in self.just_pressed

    def held(self, key):

        return self.keys[key]

    def released(self, key):

        return key in self.just_released


INPUT = InputManager()


# ============================================================
#                    SCENE BASE CLASS
# ============================================================

class Scene:

    def __init__(self, game):

        self.game = game

        self.active = False

        self.finished = False

    def enter(self):

        self.active = True

    def exit(self):

        self.active = False

    def handle_events(self, events):
        pass

    def update(self, dt):
        pass

    def draw(self, renderer):
        pass


# ============================================================
#                    SCENE MANAGER
# ============================================================

class SceneManager:

    def __init__(self, game):

        self.game = game

        self.scenes = {}

        self.current_scene = None

        self.pending_scene = None

    def register(self, name, scene):

        self.scenes[name] = scene

    def change_scene(self, name):

        if name not in self.scenes:

            raise ValueError(
                f"Scene '{name}' does not exist."
            )

        self.pending_scene = name

    def process_transition(self):

        if self.pending_scene is None:
            return

        if self.current_scene is not None:

            self.current_scene.exit()

        self.current_scene = self.scenes[
            self.pending_scene
        ]

        self.current_scene.enter()

        self.pending_scene = None

    def handle_events(self, events):

        if self.current_scene:

            self.current_scene.handle_events(
                events
            )

    def update(self, dt):

        self.process_transition()

        if self.current_scene:

            self.current_scene.update(dt)

    def draw(self, renderer):

        if self.current_scene:

            self.current_scene.draw(renderer)


# ============================================================
#                    CAMERA SYSTEM
# ============================================================

@dataclass
class Camera:

    x: float = 0.0

    y: float = 0.0

    zoom: float = 1.0

    target_x: float = 0.0

    target_y: float = 0.0

    smoothing: float = 4.0

    def update(self, dt):

        factor = min(
            1.0,
            self.smoothing * dt
        )

        self.x += (
            self.target_x - self.x
        ) * factor

        self.y += (
            self.target_y - self.y
        ) * factor

    def world_to_screen(self, position):

        x, y = position

        return (
            int((x - self.x) * self.zoom + CENTER_X),
            int((y - self.y) * self.zoom + CENTER_Y)
        )

    def follow(self, x, y):

        self.target_x = x

        self.target_y = y


CAMERA = Camera()


# ============================================================
#                    GAME STATE
# ============================================================

@dataclass
class GameState:

    running: bool = True

    paused: bool = False

    current_chapter: int = 0

    current_scene_name: str = "garden"

    magic_level: float = 0.0

    story_progress: float = 0.0

    player_position: tuple = (0, 0)

    flags: dict = field(default_factory=dict)


STATE = GameState()


# ============================================================
#                    MAIN GAME CLASS
# ============================================================

class EternalBloom:

    def __init__(self):

        self.screen = SCREEN

        self.renderer = RENDERER

        self.clock = GAME_CLOCK

        self.input = INPUT

        self.assets = ASSETS

        self.camera = CAMERA

        self.state = STATE

        self.scene_manager = SceneManager(self)

        self.running = True

        self.background_colour = Palette.VOID

    def register_scene(self, name, scene):

        self.scene_manager.register(
            name,
            scene
        )

    def switch_scene(self, name):

        self.scene_manager.change_scene(
            name
        )

    def update(self, dt, events):

        self.input.update(events)

        if self.input.quit_requested:

            self.running = False

        if self.input.pressed(pygame.K_ESCAPE):

            self.running = False

        self.scene_manager.handle_events(events)

        self.scene_manager.update(dt)

        self.camera.update(dt)

    def draw(self):

        self.renderer.clear(
            self.background_colour
        )

        self.scene_manager.draw(
            self.renderer
        )

    def run(self):

        while self.running:

            dt = self.clock.tick()

            events = pygame.event.get()

            self.update(
                dt,
                events
            )

            self.draw()

            pygame.display.flip()

        self.shutdown()

    def shutdown(self):

        pygame.quit()

        sys.exit()


# ============================================================
#                    ENGINE INITIALISED
# ============================================================

GAME = EternalBloom()

print("========================================")
print("          ETERNAL BLOOM ENGINE")
print("========================================")
print("Core systems loaded successfully.")
print("Rendering system: READY")
print("Asset manager: READY")
print("Input manager: READY")
print("Scene manager: READY")
print("Camera system: READY")
print("Game state: READY")
print("========================================")

# Scene registration and game startup
# will be added in the following parts.
# ============================================================
# PART 2 - ATMOSPHERIC ENGINE
# Glow, lighting, fog and gradients
# ============================================================

class GlowCache:
    def __init__(self):
        self.cache = {}

    def get(self, radius, color, intensity=1.0):
        key = (radius, color, intensity)
        if key in self.cache:
            return self.cache[key]

        size = radius * 2 + 2
        surface = pygame.Surface((size, size), pygame.SRCALPHA)

        for r in range(radius, 0, -2):
            alpha = int(255 * intensity * (1 - r / radius) ** 2)
            pygame.draw.circle(
                surface,
                (*color, alpha),
                (radius + 1, radius + 1),
                r
            )

        self.cache[key] = surface
        return surface

    def draw(self, target, position, radius, color, intensity=1.0):
        glow = self.get(radius, color, intensity)
        rect = glow.get_rect(center=(int(position[0]), int(position[1])))
        target.blit(glow, rect, special_flags=pygame.BLEND_RGBA_ADD)


GLOW_CACHE = GlowCache()


class LightSource:
    def __init__(self, x, y, radius, color, intensity=1.0):
        self.x = x
        self.y = y
        self.radius = radius
        self.color = color
        self.intensity = intensity
        self.phase = random.uniform(0, math.tau)
        self.speed = random.uniform(0.5, 1.5)

    def update(self, dt):
        self.phase += self.speed * dt
        self.current_intensity = self.intensity * (
            0.85 + math.sin(self.phase) * 0.15
        )

    def draw(self, surface):
        GLOW_CACHE.draw(
            surface,
            (self.x, self.y),
            self.radius,
            self.color,
            getattr(self, "current_intensity", self.intensity)
        )


class LightManager:
    def __init__(self):
        self.lights = []

    def add(self, light):
        self.lights.append(light)
        return light

    def clear(self):
        self.lights.clear()

    def update(self, dt):
        for light in self.lights:
            light.update(dt)

    def draw(self, surface):
        for light in self.lights:
            light.draw(surface)


LIGHTS = LightManager()


class FogLayer:
    def __init__(self, speed, alpha, color, scale=1.0):
        self.speed = speed
        self.alpha = alpha
        self.color = color
        self.scale = scale
        self.offset = 0

    def update(self, dt):
        self.offset += self.speed * dt

    def draw(self, surface):
        fog = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

        for i in range(5):
            x = int((self.offset * (i + 1) * 0.3) % (WIDTH + 400)) - 200
            y = int(HEIGHT * (0.35 + i * 0.12))

            pygame.draw.ellipse(
                fog,
                (*self.color, self.alpha),
                (x, y, int(500 * self.scale), int(120 * self.scale))
            )

        surface.blit(fog, (0, 0))


class FogManager:
    def __init__(self):
        self.layers = [
            FogLayer(8, 12, (130, 145, 190), 1.5),
            FogLayer(15, 18, (170, 150, 190), 1.2),
            FogLayer(25, 10, (110, 130, 180), 1.8)
        ]

    def update(self, dt):
        for layer in self.layers:
            layer.update(dt)

    def draw(self, surface):
        for layer in self.layers:
            layer.draw(surface)


FOG = FogManager()


class GradientBuilder:
    @staticmethod
    def vertical(size, top_color, bottom_color):
        width, height = size
        result = pygame.Surface(size)

        for y in range(height):
            t = y / max(1, height - 1)
            color = tuple(
                int(top_color[i] * (1 - t) + bottom_color[i] * t)
                for i in range(3)
            )
            pygame.draw.line(result, color, (0, y), (width, y))

        return result

    @staticmethod
    def radial(size, color, alpha=255):
        width, height = size
        result = pygame.Surface(size, pygame.SRCALPHA)
        center = (width // 2, height // 2)
        maximum = max(width, height) // 2

        for radius in range(maximum, 0, -4):
            strength = 1 - radius / maximum
            value = int(alpha * strength * strength)
            pygame.draw.circle(
                result,
                (*color, value),
                center,
                radius
            )

        return result


class Atmosphere:
    def __init__(self):
        self.background = GradientBuilder.vertical(
            (WIDTH, HEIGHT),
            (12, 12, 35),
            (65, 35, 75)
        )

        self.overlay = pygame.Surface(
            (WIDTH, HEIGHT),
            pygame.SRCALPHA
        )

    def update(self, dt):
        FOG.update(dt)
        LIGHTS.update(dt)

    def draw_background(self, surface):
        surface.blit(self.background, (0, 0))

    def draw_effects(self, surface):
        FOG.draw(surface)
        LIGHTS.draw(surface)


ATMOSPHERE = Atmosphere()

print("Atmospheric Engine loaded.")
# ============================================================
# PART 3 - ADVANCED PARTICLE ENGINE
# ============================================================

class Particle:

    def __init__(self, x, y, colour, velocity=(0, 0),
                 lifetime=2.0, size=4):

        self.x = float(x)
        self.y = float(y)
        self.colour = colour

        self.vx = float(velocity[0])
        self.vy = float(velocity[1])

        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.size = size

        self.alpha = 255
        self.active = True

        self.rotation = random.uniform(0, math.tau)
        self.rotation_speed = random.uniform(-2, 2)

    def update(self, dt):

        self.x += self.vx * dt
        self.y += self.vy * dt

        self.lifetime -= dt
        self.rotation += self.rotation_speed * dt

        self.alpha = int(
            255 * max(0, self.lifetime / self.max_lifetime)
        )

        if self.lifetime <= 0:
            self.active = False

    def draw(self, surface):

        if not self.active:
            return

        particle_surface = pygame.Surface(
            (self.size * 4, self.size * 4),
            pygame.SRCALPHA
        )

        pygame.draw.circle(
            particle_surface,
            (*self.colour, self.alpha),
            (self.size * 2, self.size * 2),
            self.size
        )

        surface.blit(
            particle_surface,
            (int(self.x - self.size * 2),
             int(self.y - self.size * 2))
        )


class GlowParticle(Particle):

    def __init__(self, x, y, colour, velocity=(0, 0),
                 lifetime=2.0, size=5):

        super().__init__(
            x, y, colour, velocity, lifetime, size
        )

        self.pulse = random.random() * math.tau
        self.pulse_speed = random.uniform(2, 5)

    def update(self, dt):

        super().update(dt)
        self.pulse += self.pulse_speed * dt

    def draw(self, surface):

        if not self.active:
            return

        pulse_size = self.size * (
            1 + 0.25 * math.sin(self.pulse)
        )

        glow = GLOW_CACHE.get(
            max(2, int(pulse_size * 2)),
            self.colour,
            self.alpha / 255
        )

        rect = glow.get_rect(
            center=(int(self.x), int(self.y))
        )

        surface.blit(
            glow,
            rect,
            special_flags=pygame.BLEND_RGBA_ADD
        )


class FallingPetal(Particle):

    def __init__(self, x, y, colour):

        super().__init__(
            x, y, colour,
            lifetime=random.uniform(8, 15),
            size=random.randint(4, 8)
        )

        self.vx = random.uniform(-18, 18)
        self.vy = random.uniform(25, 65)

        self.wind_phase = random.random() * math.tau
        self.wind_strength = random.uniform(8, 25)

        self.rotation_speed = random.uniform(-3, 3)

    def update(self, dt):

        self.wind_phase += dt

        self.x += (
            self.vx +
            math.sin(self.wind_phase * 1.5)
            * self.wind_strength
        ) * dt

        self.y += self.vy * dt

        self.rotation += self.rotation_speed * dt
        self.lifetime -= dt

        if self.lifetime <= 0:
            self.active = False

    def draw(self, surface):

        if not self.active:
            return

        width = self.size * 2
        height = self.size * 3

        petal = pygame.Surface(
            (width * 2, height * 2),
            pygame.SRCALPHA
        )

        pygame.draw.ellipse(
            petal,
            (*self.colour, self.alpha),
            (width // 2, height // 2, width, height)
        )

        rotated = pygame.transform.rotate(
            petal, math.degrees(self.rotation)
        )

        surface.blit(
            rotated,
            rotated.get_rect(
                center=(int(self.x), int(self.y))
            )
        )


print("Particle classes loaded.")
# ============================================================
#              PARTICLE SYSTEM MANAGER
# ============================================================

class ParticleSystem:

    def __init__(self, maximum=2500):

        self.particles = []
        self.maximum = maximum

        self.emitters = []

        self.gravity = 0
        self.wind = 0

        self.paused = False

    def add(self, particle):

        if len(self.particles) < self.maximum:
            self.particles.append(particle)

    def emit(self, x, y, colour, count=10,
             speed=80, lifetime=2):

        for _ in range(count):

            angle = random.uniform(0, math.tau)
            velocity = random.uniform(speed * 0.3, speed)

            vx = math.cos(angle) * velocity
            vy = math.sin(angle) * velocity

            particle = GlowParticle(
                x,
                y,
                colour,
                (vx, vy),
                lifetime,
                random.randint(2, 5)
            )

            self.add(particle)

    def emit_petals(self, count=1):

        colours = [
            (255, 170, 205),
            (255, 190, 220),
            (245, 150, 190),
            (255, 215, 230)
        ]

        for _ in range(count):

            x = random.randint(0, WIDTH)
            y = random.randint(-100, 0)

            petal = FallingPetal(
                x,
                y,
                random.choice(colours)
            )

            self.add(petal)

    def burst(self, x, y, colour, count=35):

        for _ in range(count):

            angle = random.uniform(0, math.tau)
            speed = random.uniform(30, 180)

            particle = GlowParticle(
                x,
                y,
                colour,
                (
                    math.cos(angle) * speed,
                    math.sin(angle) * speed
                ),
                random.uniform(0.5, 2.0),
                random.randint(2, 6)
            )

            self.add(particle)

    def update(self, dt):

        if self.paused:
            return

        for particle in self.particles:

            particle.update(dt)

            particle.vy += self.gravity * dt
            particle.vx += self.wind * dt

        self.particles = [
            particle
            for particle in self.particles
            if particle.active
        ]

    def draw(self, surface):

        for particle in self.particles:
            particle.draw(surface)

    def clear(self):
        self.particles.clear()

    def set_wind(self, value):
        self.wind = value

    def set_gravity(self, value):
        self.gravity = value


# ============================================================
#              SPECIAL PARTICLE SYSTEMS
# ============================================================

PARTICLES = ParticleSystem(3000)

PETAL_SYSTEM = ParticleSystem(1000)

MAGIC_SYSTEM = ParticleSystem(1500)

SPARK_SYSTEM = ParticleSystem(1000)


# ============================================================
#                  PARTICLE EMITTER
# ============================================================

class ParticleEmitter:

    def __init__(self, x, y, colour, rate=10):

        self.x = x
        self.y = y

        self.colour = colour
        self.rate = rate

        self.timer = 0
        self.enabled = True

    def update(self, dt, system):

        if not self.enabled:
            return

        self.timer += dt

        interval = 1 / max(1, self.rate)

        while self.timer >= interval:

            self.timer -= interval

            system.add(
                GlowParticle(
                    self.x,
                    self.y,
                    self.colour,
                    (
                        random.uniform(-15, 15),
                        random.uniform(-25, 5)
                    ),
                    random.uniform(1, 3),
                    random.randint(2, 4)
                )
            )


# ============================================================
#                  PARTICLE CONTROLLER
# ============================================================

class ParticleController:

    def __init__(self):

        self.petal_timer = 0
        self.magic_timer = 0
        self.spark_timer = 0

        self.petal_interval = 0.08
        self.magic_interval = 0.15
        self.spark_interval = 0.25

        self.enabled = True

    def update(self, dt):

        if not self.enabled:
            return

        self.petal_timer += dt
        self.magic_timer += dt
        self.spark_timer += dt

        if self.petal_timer >= self.petal_interval:

            self.petal_timer = 0

            PETAL_SYSTEM.emit_petals(1)

        if self.magic_timer >= self.magic_interval:

            self.magic_timer = 0

            x = random.randint(0, WIDTH)
            y = random.randint(0, HEIGHT)

            MAGIC_SYSTEM.add(
                GlowParticle(
                    x,
                    y,
                    (180, 150, 255),
                    (
                        random.uniform(-10, 10),
                        random.uniform(-15, 5)
                    ),
                    random.uniform(2, 4),
                    random.randint(2, 4)
                )
            )

        if self.spark_timer >= self.spark_interval:

            self.spark_timer = 0

            x = random.randint(0, WIDTH)
            y = random.randint(0, HEIGHT)

            SPARK_SYSTEM.add(
                GlowParticle(
                    x,
                    y,
                    (255, 220, 150),
                    (0, -20),
                    1.5,
                    3
                )
            )

    def draw(self, surface):

        PETAL_SYSTEM.draw(surface)
        MAGIC_SYSTEM.draw(surface)
        SPARK_SYSTEM.draw(surface)


PARTICLE_CONTROLLER = ParticleController()

print("Advanced Particle Engine loaded.")

# ============================================================
# PART 4 - PROCEDURAL DREAM SKY
# ============================================================

class Star:

    def __init__(self):

        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT)

        self.radius = random.uniform(0.5, 2.5)

        self.base_alpha = random.randint(100, 255)
        self.alpha = self.base_alpha

        self.phase = random.uniform(0, math.tau)
        self.speed = random.uniform(0.5, 2.0)

        self.colours = [
            (255, 255, 255),
            (190, 210, 255),
            (255, 220, 235),
            (220, 195, 255)
        ]

        self.colour = random.choice(self.colours)

    def update(self, dt):

        self.phase += self.speed * dt

        pulse = (math.sin(self.phase) + 1) / 2

        self.alpha = int(
            self.base_alpha * (0.55 + pulse * 0.45)
        )

    def draw(self, surface):

        star_surface = pygame.Surface(
            (8, 8),
            pygame.SRCALPHA
        )

        pygame.draw.circle(
            star_surface,
            (*self.colour, self.alpha),
            (4, 4),
            max(1, int(self.radius))
        )

        surface.blit(
            star_surface,
            (int(self.x - 4), int(self.y - 4))
        )


class ShootingStar:

    def __init__(self):

        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT // 2)

        self.vx = random.uniform(300, 500)
        self.vy = random.uniform(100, 220)

        self.length = random.randint(60, 130)

        self.life = random.uniform(0.5, 1.2)
        self.active = True

    def update(self, dt):

        self.x += self.vx * dt
        self.y += self.vy * dt

        self.life -= dt

        if self.life <= 0:
            self.active = False

    def draw(self, surface):

        if not self.active:
            return

        tail_x = self.x - self.length
        tail_y = self.y - self.length * 0.35

        pygame.draw.line(
            surface,
            (180, 200, 255),
            (int(tail_x), int(tail_y)),
            (int(self.x), int(self.y)),
            2
        )


class Constellation:

    def __init__(self, points):

        self.points = points

    def draw(self, surface):

        for i in range(len(self.points) - 1):

            pygame.draw.line(
                surface,
                (90, 110, 170),
                self.points[i],
                self.points[i + 1],
                1
            )

        for point in self.points:

            pygame.draw.circle(
                surface,
                (220, 225, 255),
                point,
                3
            )


class Moon:

    def __init__(self):

        self.x = WIDTH * 0.78
        self.y = HEIGHT * 0.20

        self.radius = 55

        self.phase = 0
        self.glow_radius = 150

    def update(self, dt):

        self.phase += dt

    def draw(self, surface):

        GLOW_CACHE.draw(
            surface,
            (self.x, self.y),
            self.glow_radius,
            (150, 165, 255),
            0.7
        )

        pygame.draw.circle(
            surface,
            (245, 240, 225),
            (int(self.x), int(self.y)),
            self.radius
        )

        pygame.draw.circle(
            surface,
            (220, 220, 235),
            (int(self.x - 15), int(self.y - 10)),
            7
        )

        pygame.draw.circle(
            surface,
            (225, 220, 235),
            (int(self.x + 18), int(self.y + 17)),
            5
        )


# ============================================================
#                    DREAM SKY MANAGER
# ============================================================

class DreamSky:

    def __init__(self, star_count=220):

        self.stars = [
            Star() for _ in range(star_count)
        ]

        self.shooting_stars = []

        self.moon = Moon()

        self.shooting_timer = 0

        self.shooting_interval = random.uniform(4, 9)

        self.constellations = []

        self.create_constellations()

    def create_constellations(self):

        for _ in range(3):

            points = []

            start_x = random.randint(100, WIDTH - 300)
            start_y = random.randint(50, HEIGHT // 2)

            for i in range(5):

                points.append((
                    start_x + i * 35,
                    start_y + random.randint(-30, 30)
                ))

            self.constellations.append(
                Constellation(points)
            )

    def update(self, dt):

        for star in self.stars:
            star.update(dt)

        self.moon.update(dt)

        self.shooting_timer += dt

        if self.shooting_timer >= self.shooting_interval:

            self.shooting_timer = 0

            self.shooting_interval = random.uniform(4, 9)

            self.shooting_stars.append(
                ShootingStar()
            )

        for shooting_star in self.shooting_stars:
            shooting_star.update(dt)

        self.shooting_stars = [
            star for star in self.shooting_stars
            if star.active
        ]

    def draw(self, surface):

        for star in self.stars:
            star.draw(surface)

        for constellation in self.constellations:
            constellation.draw(surface)

        self.moon.draw(surface)

        for shooting_star in self.shooting_stars:
            shooting_star.draw(surface)


DREAM_SKY = DreamSky()

print("Dream Sky Engine loaded.")
# ============================================================
# PART 5 - DREAM GARDEN TERRAIN
# ============================================================

class Mountain:

    def __init__(self, x, base_y, width, height, colour):

        self.x = x
        self.base_y = base_y
        self.width = width
        self.height = height
        self.colour = colour

        self.points = [
            (x, base_y),
            (x + width * 0.25, base_y - height * 0.55),
            (x + width * 0.48, base_y - height),
            (x + width * 0.72, base_y - height * 0.48),
            (x + width, base_y)
        ]

    def draw(self, surface):

        pygame.draw.polygon(
            surface,
            self.colour,
            self.points
        )


class MountainRange:

    def __init__(self, count=9):

        self.mountains = []

        colours = [
            (35, 35, 75),
            (42, 38, 85),
            (50, 42, 95)
        ]

        for i in range(count):

            x = i * (WIDTH // (count - 1)) - 100

            mountain = Mountain(
                x,
                HEIGHT * 0.68,
                random.randint(180, 340),
                random.randint(130, 280),
                random.choice(colours)
            )

            self.mountains.append(mountain)

    def draw(self, surface):

        for mountain in self.mountains:
            mountain.draw(surface)


class RollingHill:

    def __init__(self, base_y, amplitude, colour, phase=0):

        self.base_y = base_y
        self.amplitude = amplitude
        self.colour = colour
        self.phase = phase

    def get_points(self, offset=0):

        points = [(0, HEIGHT)]

        for x in range(0, WIDTH + 30, 30):

            wave = math.sin(
                x * 0.004 + self.phase + offset
            )

            wave2 = math.sin(
                x * 0.009 + self.phase * 2
            )

            y = (
                self.base_y
                + wave * self.amplitude
                + wave2 * self.amplitude * 0.25
            )

            points.append((x, int(y)))

        points.append((WIDTH, HEIGHT))

        return points

    def draw(self, surface, offset=0):

        pygame.draw.polygon(
            surface,
            self.colour,
            self.get_points(offset)
        )


class Terrain:

    def __init__(self):

        self.mountains = MountainRange()

        self.hills = [
            RollingHill(
                HEIGHT * 0.70,
                35,
                (42, 40, 85),
                0
            ),
            RollingHill(
                HEIGHT * 0.79,
                45,
                (38, 48, 78),
                1.5
            ),
            RollingHill(
                HEIGHT * 0.88,
                35,
                (29, 42, 65),
                3.0
            ),
            RollingHill(
                HEIGHT * 0.96,
                25,
                (22, 35, 52),
                4.5
            )
        ]

        self.time = 0

    def update(self, dt):

        self.time += dt * 0.08

    def draw(self, surface):

        self.mountains.draw(surface)

        for index, hill in enumerate(self.hills):

            offset = self.time * (index + 1) * 0.3

            hill.draw(surface, offset)


# ============================================================
#                 TERRAIN DECORATION
# ============================================================

class GrassBlade:

    def __init__(self, x, y):

        self.x = x
        self.y = y

        self.height = random.randint(8, 22)

        self.phase = random.random() * math.tau

        self.speed = random.uniform(1, 3)

        self.colour = random.choice([
            (65, 100, 85),
            (75, 115, 90),
            (90, 120, 100)
        ])

    def update(self, dt):

        self.phase += self.speed * dt

    def draw(self, surface):

        sway = math.sin(self.phase) * 5

        pygame.draw.line(
            surface,
            self.colour,
            (int(self.x), int(self.y)),
            (
                int(self.x + sway),
                int(self.y - self.height)
            ),
            2
        )


class GrassField:

    def __init__(self, count=350):

        self.blades = []

        for _ in range(count):

            x = random.randint(0, WIDTH)
            y = random.randint(int(HEIGHT * 0.82), HEIGHT)

            self.blades.append(
                GrassBlade(x, y)
            )

    def update(self, dt):

        for blade in self.blades:
            blade.update(dt)

    def draw(self, surface):

        for blade in self.blades:
            blade.draw(surface)


# ============================================================
#                    TERRAIN ENGINE
# ============================================================

TERRAIN = Terrain()

GRASS_FIELD = GrassField()

print("Dream Garden Terrain loaded.")
# ============================================================
# PART 6 - PROCEDURAL FLOWER ENGINE
# ============================================================

class Flower:

    def __init__(self, x, y, colour=None):

        self.x = x
        self.y = y

        self.colour = colour or random.choice([
            (255, 150, 195),
            (255, 205, 225),
            (190, 150, 255),
            (255, 220, 150),
            (170, 210, 255)
        ])

        self.size = random.randint(5, 12)

        self.stem_length = random.randint(25, 65)

        self.phase = random.random() * math.tau

        self.sway_speed = random.uniform(0.8, 1.8)

        self.sway_amount = random.uniform(2, 7)

        self.bloom = random.uniform(0.7, 1.0)

        self.glow = random.uniform(0.2, 0.8)

    def update(self, dt):

        self.phase += self.sway_speed * dt

    def draw(self, surface):

        sway = math.sin(self.phase) * self.sway_amount

        stem_top = (
            int(self.x + sway),
            int(self.y - self.stem_length)
        )

        pygame.draw.line(
            surface,
            (65, 125, 85),
            (int(self.x), int(self.y)),
            stem_top,
            2
        )

        center = stem_top

        petal_count = 6

        for i in range(petal_count):

            angle = math.tau * i / petal_count

            px = center[0] + math.cos(angle) * self.size * 0.8
            py = center[1] + math.sin(angle) * self.size * 0.8

            pygame.draw.circle(
                surface,
                self.colour,
                (int(px), int(py)),
                max(2, int(self.size * self.bloom * 0.55))
            )

        pygame.draw.circle(
            surface,
            (255, 225, 150),
            center,
            max(2, self.size // 3)
        )


class GlowingFlower(Flower):

    def __init__(self, x, y, colour=None):

        super().__init__(x, y, colour)

        self.glow_phase = random.random() * math.tau

    def update(self, dt):

        super().update(dt)

        self.glow_phase += dt * 2

    def draw(self, surface):

        sway = math.sin(self.phase) * self.sway_amount

        center = (
            int(self.x + sway),
            int(self.y - self.stem_length)
        )

        intensity = 0.5 + (
            math.sin(self.glow_phase) + 1
        ) * 0.25

        GLOW_CACHE.draw(
            surface,
            center,
            self.size * 5,
            self.colour,
            intensity
        )

        super().draw(surface)


class FlowerField:

    def __init__(self, count=100):

        self.flowers = []

        for _ in range(count):

            x = random.randint(0, WIDTH)

            y = random.randint(
                int(HEIGHT * 0.80),
                HEIGHT + 30
            )

            if random.random() < 0.25:

                flower = GlowingFlower(x, y)

            else:

                flower = Flower(x, y)

            self.flowers.append(flower)

    def update(self, dt):

        for flower in self.flowers:
            flower.update(dt)

    def draw(self, surface):

        for flower in self.flowers:
            flower.draw(surface)


# ============================================================
#                  SPECIAL DREAM FLOWERS
# ============================================================

class FloatingFlower:

    def __init__(self):

        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT)

        self.base_y = self.y

        self.phase = random.random() * math.tau

        self.speed = random.uniform(0.4, 1.2)

        self.colour = random.choice([
            (255, 170, 210),
            (210, 170, 255),
            (255, 225, 160)
        ])

    def update(self, dt):

        self.phase += self.speed * dt

        self.y = (
            self.base_y +
            math.sin(self.phase) * 12
        )

        self.x += math.sin(self.phase * 0.5) * 5 * dt

        if self.x < -20:
            self.x = WIDTH + 20

        if self.x > WIDTH + 20:
            self.x = -20

    def draw(self, surface):

        center = (int(self.x), int(self.y))

        for i in range(5):

            angle = math.tau * i / 5

            px = center[0] + math.cos(angle) * 6
            py = center[1] + math.sin(angle) * 6

            pygame.draw.circle(
                surface,
                self.colour,
                (int(px), int(py)),
                5
            )

        pygame.draw.circle(
            surface,
            (255, 235, 170),
            center,
            3
        )


class FloatingFlowerField:

    def __init__(self, count=18):

        self.flowers = [
            FloatingFlower()
            for _ in range(count)
        ]

    def update(self, dt):

        for flower in self.flowers:
            flower.update(dt)

    def draw(self, surface):

        for flower in self.flowers:
            flower.draw(surface)


# ============================================================
#                    FLOWER ENGINE
# ============================================================

FLOWER_FIELD = FlowerField(130)

FLOATING_FLOWERS = FloatingFlowerField(20)

print("Dream Flower Engine loaded.")
# ============================================================
# PART 7 - DREAM TREES AND ENCHANTED FOREST
# SECTION 1: TREE GENERATION
# ============================================================

class TreeBranch:

    def __init__(self, start, end, thickness, colour):
        self.start = start
        self.end = end
        self.thickness = thickness
        self.colour = colour

    def draw(self, surface):
        pygame.draw.line(
            surface,
            self.colour,
            self.start,
            self.end,
            max(1, int(self.thickness))
        )


class TreeLeaf:

    def __init__(self, x, y, colour):
        self.x = float(x)
        self.y = float(y)

        self.colour = colour

        self.size = random.randint(3, 7)

        self.phase = random.random() * math.tau
        self.speed = random.uniform(0.5, 2.0)

        self.sway = random.uniform(1, 5)

    def update(self, dt):
        self.phase += self.speed * dt

    def draw(self, surface):
        offset = math.sin(self.phase) * self.sway

        pygame.draw.circle(
            surface,
            self.colour,
            (int(self.x + offset), int(self.y)),
            self.size
        )


class TreeGenerator:

    def __init__(self, x, ground_y, height, seed=None):

        self.x = x
        self.ground_y = ground_y
        self.height = height

        self.branches = []
        self.leaves = []

        self.seed = seed

        self.trunk_colour = random.choice([
            (55, 42, 65),
            (65, 45, 70),
            (75, 55, 75),
            (48, 43, 65)
        ])

        self.leaf_colours = [
            (80, 125, 105),
            (95, 145, 115),
            (110, 150, 125),
            (125, 145, 155),
            (145, 125, 165)
        ]

        self.generate()

    def generate(self):

        if self.seed is not None:
            random.seed(self.seed)

        self.branches.clear()
        self.leaves.clear()

        self._grow(
            self.x,
            self.ground_y,
            -math.pi / 2,
            self.height,
            max(3, self.height * 0.09),
            0
        )

    def _grow(
        self,
        x,
        y,
        angle,
        length,
        thickness,
        depth
    ):

        if depth > 7 or length < 7:
            self._create_leaves(x, y)
            return

        bend = random.uniform(-0.12, 0.12)

        new_angle = angle + bend

        end_x = x + math.cos(new_angle) * length
        end_y = y + math.sin(new_angle) * length

        self.branches.append(
            TreeBranch(
                (int(x), int(y)),
                (int(end_x), int(end_y)),
                thickness,
                self.trunk_colour
            )
        )

        if depth < 2:
            child_count = 2

        else:
            child_count = random.choice([1, 2, 3])

        for _ in range(child_count):

            spread = random.uniform(0.25, 0.75)

            direction = random.choice([-1, 1])

            child_angle = new_angle + direction * spread

            child_length = length * random.uniform(
                0.62,
                0.82
            )

            child_thickness = thickness * 0.68

            self._grow(
                end_x,
                end_y,
                child_angle,
                child_length,
                child_thickness,
                depth + 1
            )

    def _create_leaves(self, x, y):

        for _ in range(random.randint(5, 12)):

            leaf_x = x + random.randint(-18, 18)
            leaf_y = y + random.randint(-15, 15)

            colour = random.choice(self.leaf_colours)

            self.leaves.append(
                TreeLeaf(leaf_x, leaf_y, colour)
            )

    def update(self, dt):

        for leaf in self.leaves:
            leaf.update(dt)

    def draw(self, surface):

        for branch in self.branches:
            branch.draw(surface)

        for leaf in self.leaves:
            leaf.draw(surface)


# ============================================================
#                  GLOWING DREAM TREE
# ============================================================

class GlowingTree(TreeGenerator):

    def __init__(self, x, ground_y, height):

        super().__init__(x, ground_y, height)

        self.glow_phase = random.random() * math.tau

        self.glow_speed = random.uniform(0.5, 1.2)

        self.glow_colour = random.choice([
            (130, 100, 255),
            (100, 170, 255),
            (255, 130, 200),
            (170, 120, 255)
        ])

    def update(self, dt):

        super().update(dt)

        self.glow_phase += self.glow_speed * dt

    def draw(self, surface):

        intensity = (
            0.35 +
            (math.sin(self.glow_phase) + 1) * 0.2
        )

        GLOW_CACHE.draw(
            surface,
            (self.x, self.ground_y - self.height * 0.65),
            int(self.height * 0.65),
            self.glow_colour,
            intensity
        )

        super().draw(surface)


# ============================================================
#                    PINE TREE
# ============================================================

class PineTree:

    def __init__(self, x, ground_y, height):

        self.x = x
        self.ground_y = ground_y
        self.height = height

        self.colour = random.choice([
            (35, 75, 75),
            (40, 85, 85),
            (45, 70, 90)
        ])

        self.layers = []

        for i in range(5):

            layer_y = (
                ground_y - height * (0.25 + i * 0.15)
            )

            layer_width = height * (
                0.55 - i * 0.075
            )

            self.layers.append((
                layer_y,
                layer_width
            ))

    def draw(self, surface):

        pygame.draw.rect(
            surface,
            (65, 45, 55),
            (
                int(self.x - 5),
                int(self.ground_y - self.height * 0.3),
                10,
                int(self.height * 0.3)
            )
        )

        for y, width in self.layers:

            points = [
                (self.x, y - self.height * 0.3),
                (self.x - width, y + self.height * 0.25),
                (self.x + width, y + self.height * 0.25)
            ]

            pygame.draw.polygon(
                surface,
                self.colour,
                points
            )


# ============================================================
#                    FOREST TREE
# ============================================================

class ForestTree:

    def __init__(self, x, ground_y, height, tree_type="normal"):

        self.tree_type = tree_type

        if tree_type == "glowing":

            self.tree = GlowingTree(
                x,
                ground_y,
                height
            )

        elif tree_type == "pine":

            self.tree = PineTree(
                x,
                ground_y,
                height
            )

        else:

            self.tree = TreeGenerator(
                x,
                ground_y,
                height
            )

    def update(self, dt):

        if hasattr(self.tree, "update"):
            self.tree.update(dt)

    def draw(self, surface):

        self.tree.draw(surface)


# ============================================================
#                 ENCHANTED FOREST GENERATOR
# ============================================================

class EnchantedForest:

    def __init__(self, count=28):

        self.trees = []

        self.create_forest(count)

    def create_forest(self, count):

        self.trees.clear()

        for _ in range(count):

            x = random.randint(-50, WIDTH + 50)

            ground_y = random.randint(
                int(HEIGHT * 0.68),
                int(HEIGHT * 0.95)
            )

            height = random.randint(90, 260)

            choice = random.random()

            if choice < 0.15:
                tree_type = "glowing"

            elif choice < 0.40:
                tree_type = "pine"

            else:
                tree_type = "normal"

            self.trees.append(
                ForestTree(
                    x,
                    ground_y,
                    height,
                    tree_type
                )
            )

        self.trees.sort(
            key=lambda item: (
                item.tree.ground_y
                if hasattr(item.tree, "ground_y")
                else item.tree.ground_y
            )
        )

    def update(self, dt):

        for tree in self.trees:
            tree.update(dt)

    def draw(self, surface):

        for tree in self.trees:
            tree.draw(surface)


print("Dream Forest Generation loaded.")
# ============================================================
# PART 8 - ANCIENT FOREST AND MAGICAL VEGETATION
# ============================================================

class AncientTree:

    def __init__(self, x, y, height):

        self.x = x
        self.y = y
        self.height = height

        self.width = height * 0.22

        self.phase = random.random() * math.tau

        self.leaves = []

        self.generate_leaves()

    def generate_leaves(self):

        for _ in range(100):

            x = self.x + random.randint(
                -int(self.height * 0.55),
                int(self.height * 0.55)
            )

            y = self.y - self.height * random.uniform(
                0.65,
                1.15
            )

            self.leaves.append((
                x,
                y,
                random.choice([
                    (65, 110, 90),
                    (75, 125, 100),
                    (90, 130, 110),
                    (100, 115, 130)
                ])
            ))

    def update(self, dt):

        self.phase += dt

    def draw(self, surface):

        pygame.draw.rect(
            surface,
            (65, 45, 55),
            (
                int(self.x - self.width / 2),
                int(self.y - self.height * 0.7),
                int(self.width),
                int(self.height * 0.7)
            )
        )

        for side in [-1, 1]:

            pygame.draw.line(
                surface,
                (65, 45, 55),
                (int(self.x), int(self.y - self.height * 0.5)),
                (
                    int(self.x + side * self.height * 0.3),
                    int(self.y - self.height * 0.85)
                ),
                12
            )

        for x, y, colour in self.leaves:

            sway = math.sin(self.phase + x * 0.01) * 3

            pygame.draw.circle(
                surface,
                colour,
                (int(x + sway), int(y)),
                random.randint(3, 6)
            )


class Bush:

    def __init__(self, x, y, scale=1.0):

        self.x = x
        self.y = y
        self.scale = scale

        self.colour = random.choice([
            (35, 85, 65),
            (45, 100, 75),
            (55, 95, 85),
            (50, 75, 80)
        ])

        self.leaves = []

        for _ in range(18):

            offset_x = random.randint(-35, 35) * scale
            offset_y = random.randint(-25, 10) * scale

            radius = random.randint(9, 17) * scale

            self.leaves.append((
                offset_x,
                offset_y,
                radius
            ))

    def draw(self, surface):

        for ox, oy, radius in self.leaves:

            pygame.draw.circle(
                surface,
                self.colour,
                (
                    int(self.x + ox),
                    int(self.y + oy)
                ),
                int(radius)
            )


class Mushroom:

    def __init__(self, x, y):

        self.x = x
        self.y = y

        self.size = random.uniform(0.6, 1.4)

        self.cap_colour = random.choice([
            (180, 95, 150),
            (150, 110, 210),
            (200, 115, 150)
        ])

    def draw(self, surface):

        width = int(22 * self.size)
        height = int(14 * self.size)

        pygame.draw.rect(
            surface,
            (220, 205, 190),
            (
                int(self.x - 3 * self.size),
                int(self.y - 10 * self.size),
                int(6 * self.size),
                int(15 * self.size)
            )
        )

        pygame.draw.ellipse(
            surface,
            self.cap_colour,
            (
                int(self.x - width / 2),
                int(self.y - height),
                width,
                height
            )
        )

        GLOW_CACHE.draw(
            surface,
            (self.x, self.y - 8 * self.size),
            int(18 * self.size),
            self.cap_colour,
            0.3
        )


class HangingVine:

    def __init__(self, x, top_y, length):

        self.x = x
        self.top_y = top_y
        self.length = length

        self.phase = random.random() * math.tau

        self.leaf_positions = []

        for i in range(1, 7):

            self.leaf_positions.append(
                self.length * i / 7
            )

    def update(self, dt):

        self.phase += dt

    def draw(self, surface):

        sway = math.sin(self.phase) * 7

        pygame.draw.line(
            surface,
            (65, 120, 85),
            (int(self.x), int(self.top_y)),
            (
                int(self.x + sway),
                int(self.top_y + self.length)
            ),
            3
        )

        for index, position in enumerate(self.leaf_positions):

            leaf_x = self.x + sway * position / self.length

            leaf_y = self.top_y + position

            direction = -1 if index % 2 else 1

            pygame.draw.ellipse(
                surface,
                (75, 140, 95),
                (
                    int(leaf_x),
                    int(leaf_y),
                    direction * 12 + 12,
                    8
                )
            )


class GlowingPlant:

    def __init__(self, x, y):

        self.x = x
        self.y = y

        self.phase = random.random() * math.tau

        self.colour = random.choice([
            (100, 220, 180),
            (150, 130, 255),
            (255, 150, 210)
        ])

    def update(self, dt):

        self.phase += dt * 2

    def draw(self, surface):

        intensity = (
            0.4 + 0.4 * math.sin(self.phase)
        )

        GLOW_CACHE.draw(
            surface,
            (self.x, self.y),
            35,
            self.colour,
            intensity
        )

        pygame.draw.circle(
            surface,
            self.colour,
            (int(self.x), int(self.y)),
            4
        )


class Firefly:

    def __init__(self):

        self.x = random.randint(0, WIDTH)
        self.y = random.randint(HEIGHT // 3, HEIGHT)

        self.phase = random.random() * math.tau

        self.speed = random.uniform(0.5, 2)

        self.colour = random.choice([
            (180, 255, 170),
            (255, 230, 140),
            (160, 220, 255)
        ])

    def update(self, dt):

        self.phase += self.speed * dt

        self.x += math.sin(self.phase) * 12 * dt

        self.y += math.cos(self.phase * 0.7) * 8 * dt

        self.x = max(0, min(WIDTH, self.x))
        self.y = max(0, min(HEIGHT, self.y))

    def draw(self, surface):

        intensity = (
            math.sin(self.phase * 2) + 1
        ) / 2

        GLOW_CACHE.draw(
            surface,
            (self.x, self.y),
            18,
            self.colour,
            intensity
        )

        pygame.draw.circle(
            surface,
            self.colour,
            (int(self.x), int(self.y)),
            2
        )


# ============================================================
#              ANCIENT FOREST DECORATION MANAGER
# ============================================================

class ForestDecoration:

    def __init__(self):

        self.ancient_trees = []
        self.bushes = []
        self.mushrooms = []
        self.vines = []
        self.glowing_plants = []
        self.fireflies = []

        self.generate()

    def generate(self):

        for _ in range(5):

            x = random.randint(-50, WIDTH + 50)

            y = random.randint(
                int(HEIGHT * 0.75),
                HEIGHT
            )

            height = random.randint(180, 300)

            self.ancient_trees.append(
                AncientTree(x, y, height)
            )

        for _ in range(35):

            self.bushes.append(
                Bush(
                    random.randint(0, WIDTH),
                    random.randint(int(HEIGHT * 0.85), HEIGHT),
                    random.uniform(0.6, 1.4)
                )
            )

        for _ in range(30):

            self.mushrooms.append(
                Mushroom(
                    random.randint(0, WIDTH),
                    random.randint(int(HEIGHT * 0.88), HEIGHT)
                )
            )

        for _ in range(12):

            self.vines.append(
                HangingVine(
                    random.randint(0, WIDTH),
                    random.randint(0, HEIGHT // 3),
                    random.randint(60, 180)
                )
            )

        for _ in range(18):

            self.glowing_plants.append(
                GlowingPlant(
                    random.randint(0, WIDTH),
                    random.randint(int(HEIGHT * 0.8), HEIGHT)
                )
            )

        for _ in range(35):

            self.fireflies.append(Firefly())

    def update(self, dt):

        for tree in self.ancient_trees:
            tree.update(dt)

        for vine in self.vines:
            vine.update(dt)

        for plant in self.glowing_plants:
            plant.update(dt)

        for firefly in self.fireflies:
            firefly.update(dt)

    def draw_background(self, surface):

        for tree in self.ancient_trees:
            tree.draw(surface)

        for vine in self.vines:
            vine.draw(surface)

    def draw_foreground(self, surface):

        for bush in self.bushes:
            bush.draw(surface)

        for mushroom in self.mushrooms:
            mushroom.draw(surface)

        for plant in self.glowing_plants:
            plant.draw(surface)

        for firefly in self.fireflies:
            firefly.draw(surface)


FOREST_DECORATION = ForestDecoration()

print("Ancient Forest Engine loaded.")
# ============================================================
# PART 8 - ANCIENT FOREST AND MAGICAL VEGETATION
# ============================================================

class AncientTree:

    def __init__(self, x, y, height):

        self.x = x
        self.y = y
        self.height = height

        self.width = height * 0.22

        self.phase = random.random() * math.tau

        self.leaves = []

        self.generate_leaves()

    def generate_leaves(self):

        for _ in range(100):

            x = self.x + random.randint(
                -int(self.height * 0.55),
                int(self.height * 0.55)
            )

            y = self.y - self.height * random.uniform(
                0.65,
                1.15
            )

            self.leaves.append((
                x,
                y,
                random.choice([
                    (65, 110, 90),
                    (75, 125, 100),
                    (90, 130, 110),
                    (100, 115, 130)
                ])
            ))

    def update(self, dt):

        self.phase += dt

    def draw(self, surface):

        pygame.draw.rect(
            surface,
            (65, 45, 55),
            (
                int(self.x - self.width / 2),
                int(self.y - self.height * 0.7),
                int(self.width),
                int(self.height * 0.7)
            )
        )

        for side in [-1, 1]:

            pygame.draw.line(
                surface,
                (65, 45, 55),
                (int(self.x), int(self.y - self.height * 0.5)),
                (
                    int(self.x + side * self.height * 0.3),
                    int(self.y - self.height * 0.85)
                ),
                12
            )

        for x, y, colour in self.leaves:

            sway = math.sin(self.phase + x * 0.01) * 3

            pygame.draw.circle(
                surface,
                colour,
                (int(x + sway), int(y)),
                random.randint(3, 6)
            )


class Bush:

    def __init__(self, x, y, scale=1.0):

        self.x = x
        self.y = y
        self.scale = scale

        self.colour = random.choice([
            (35, 85, 65),
            (45, 100, 75),
            (55, 95, 85),
            (50, 75, 80)
        ])

        self.leaves = []

        for _ in range(18):

            offset_x = random.randint(-35, 35) * scale
            offset_y = random.randint(-25, 10) * scale

            radius = random.randint(9, 17) * scale

            self.leaves.append((
                offset_x,
                offset_y,
                radius
            ))

    def draw(self, surface):

        for ox, oy, radius in self.leaves:

            pygame.draw.circle(
                surface,
                self.colour,
                (
                    int(self.x + ox),
                    int(self.y + oy)
                ),
                int(radius)
            )


class Mushroom:

    def __init__(self, x, y):

        self.x = x
        self.y = y

        self.size = random.uniform(0.6, 1.4)

        self.cap_colour = random.choice([
            (180, 95, 150),
            (150, 110, 210),
            (200, 115, 150)
        ])

    def draw(self, surface):

        width = int(22 * self.size)
        height = int(14 * self.size)

        pygame.draw.rect(
            surface,
            (220, 205, 190),
            (
                int(self.x - 3 * self.size),
                int(self.y - 10 * self.size),
                int(6 * self.size),
                int(15 * self.size)
            )
        )

        pygame.draw.ellipse(
            surface,
            self.cap_colour,
            (
                int(self.x - width / 2),
                int(self.y - height),
                width,
                height
            )
        )

        GLOW_CACHE.draw(
            surface,
            (self.x, self.y - 8 * self.size),
            int(18 * self.size),
            self.cap_colour,
            0.3
        )


class HangingVine:

    def __init__(self, x, top_y, length):

        self.x = x
        self.top_y = top_y
        self.length = length

        self.phase = random.random() * math.tau

        self.leaf_positions = []

        for i in range(1, 7):

            self.leaf_positions.append(
                self.length * i / 7
            )

    def update(self, dt):

        self.phase += dt

    def draw(self, surface):

        sway = math.sin(self.phase) * 7

        pygame.draw.line(
            surface,
            (65, 120, 85),
            (int(self.x), int(self.top_y)),
            (
                int(self.x + sway),
                int(self.top_y + self.length)
            ),
            3
        )

        for index, position in enumerate(self.leaf_positions):

            leaf_x = self.x + sway * position / self.length

            leaf_y = self.top_y + position

            direction = -1 if index % 2 else 1

            pygame.draw.ellipse(
                surface,
                (75, 140, 95),
                (
                    int(leaf_x),
                    int(leaf_y),
                    direction * 12 + 12,
                    8
                )
            )


class GlowingPlant:

    def __init__(self, x, y):

        self.x = x
        self.y = y

        self.phase = random.random() * math.tau

        self.colour = random.choice([
            (100, 220, 180),
            (150, 130, 255),
            (255, 150, 210)
        ])

    def update(self, dt):

        self.phase += dt * 2

    def draw(self, surface):

        intensity = (
            0.4 + 0.4 * math.sin(self.phase)
        )

        GLOW_CACHE.draw(
            surface,
            (self.x, self.y),
            35,
            self.colour,
            intensity
        )

        pygame.draw.circle(
            surface,
            self.colour,
            (int(self.x), int(self.y)),
            4
        )


class Firefly:

    def __init__(self):

        self.x = random.randint(0, WIDTH)
        self.y = random.randint(HEIGHT // 3, HEIGHT)

        self.phase = random.random() * math.tau

        self.speed = random.uniform(0.5, 2)

        self.colour = random.choice([
            (180, 255, 170),
            (255, 230, 140),
            (160, 220, 255)
        ])

    def update(self, dt):

        self.phase += self.speed * dt

        self.x += math.sin(self.phase) * 12 * dt

        self.y += math.cos(self.phase * 0.7) * 8 * dt

        self.x = max(0, min(WIDTH, self.x))
        self.y = max(0, min(HEIGHT, self.y))

    def draw(self, surface):

        intensity = (
            math.sin(self.phase * 2) + 1
        ) / 2

        GLOW_CACHE.draw(
            surface,
            (self.x, self.y),
            18,
            self.colour,
            intensity
        )

        pygame.draw.circle(
            surface,
            self.colour,
            (int(self.x), int(self.y)),
            2
        )


# ============================================================
#              ANCIENT FOREST DECORATION MANAGER
# ============================================================

class ForestDecoration:

    def __init__(self):

        self.ancient_trees = []
        self.bushes = []
        self.mushrooms = []
        self.vines = []
        self.glowing_plants = []
        self.fireflies = []

        self.generate()

    def generate(self):

        for _ in range(5):

            x = random.randint(-50, WIDTH + 50)

            y = random.randint(
                int(HEIGHT * 0.75),
                HEIGHT
            )

            height = random.randint(180, 300)

            self.ancient_trees.append(
                AncientTree(x, y, height)
            )

        for _ in range(35):

            self.bushes.append(
                Bush(
                    random.randint(0, WIDTH),
                    random.randint(int(HEIGHT * 0.85), HEIGHT),
                    random.uniform(0.6, 1.4)
                )
            )

        for _ in range(30):

            self.mushrooms.append(
                Mushroom(
                    random.randint(0, WIDTH),
                    random.randint(int(HEIGHT * 0.88), HEIGHT)
                )
            )

        for _ in range(12):

            self.vines.append(
                HangingVine(
                    random.randint(0, WIDTH),
                    random.randint(0, HEIGHT // 3),
                    random.randint(60, 180)
                )
            )

        for _ in range(18):

            self.glowing_plants.append(
                GlowingPlant(
                    random.randint(0, WIDTH),
                    random.randint(int(HEIGHT * 0.8), HEIGHT)
                )
            )

        for _ in range(35):

            self.fireflies.append(Firefly())

    def update(self, dt):

        for tree in self.ancient_trees:
            tree.update(dt)

        for vine in self.vines:
            vine.update(dt)

        for plant in self.glowing_plants:
            plant.update(dt)

        for firefly in self.fireflies:
            firefly.update(dt)

    def draw_background(self, surface):

        for tree in self.ancient_trees:
            tree.draw(surface)

        for vine in self.vines:
            vine.draw(surface)

    def draw_foreground(self, surface):

        for bush in self.bushes:
            bush.draw(surface)

        for mushroom in self.mushrooms:
            mushroom.draw(surface)

        for plant in self.glowing_plants:
            plant.draw(surface)

        for firefly in self.fireflies:
            firefly.draw(surface)


FOREST_DECORATION = ForestDecoration()

print("Ancient Forest Engine loaded.")
# ============================================================
# PART 9 - ENCHANTED WATER ENGINE
# ============================================================

class WaterRipple:

    def __init__(self, x, y, maximum_radius=45):

        self.x = x
        self.y = y

        self.radius = 1
        self.maximum_radius = maximum_radius

        self.speed = random.uniform(15, 35)

        self.alpha = 180
        self.active = True

    def update(self, dt):

        self.radius += self.speed * dt

        self.alpha = int(
            180 * (1 - self.radius / self.maximum_radius)
        )

        if self.radius >= self.maximum_radius:
            self.active = False

    def draw(self, surface):

        if not self.active:
            return

        pygame.draw.ellipse(
            surface,
            (130, 175, 220, max(0, self.alpha)),
            (
                int(self.x - self.radius),
                int(self.y - self.radius * 0.25),
                int(self.radius * 2),
                int(self.radius * 0.5)
            ),
            1
        )


class WaterSparkle:

    def __init__(self, x, y):

        self.x = x
        self.y = y

        self.phase = random.random() * math.tau

        self.speed = random.uniform(1, 3)

        self.size = random.randint(1, 3)

    def update(self, dt):

        self.phase += self.speed * dt

    def draw(self, surface):

        brightness = (
            math.sin(self.phase) + 1
        ) / 2

        if brightness > 0.7:

            colour = (
                180,
                205,
                255
            )

            pygame.draw.circle(
                surface,
                colour,
                (int(self.x), int(self.y)),
                self.size
            )


class FloatingWaterLight:

    def __init__(self):

        self.x = random.randint(0, WIDTH)

        self.y = random.randint(
            int(HEIGHT * 0.55),
            int(HEIGHT * 0.85)
        )

        self.base_y = self.y

        self.phase = random.random() * math.tau

        self.speed = random.uniform(0.5, 1.5)

        self.colour = random.choice([
            (160, 210, 255),
            (210, 180, 255),
            (255, 220, 190)
        ])

    def update(self, dt):

        self.phase += self.speed * dt

        self.y = (
            self.base_y +
            math.sin(self.phase) * 8
        )

        self.x += math.cos(self.phase * 0.5) * 5 * dt

    def draw(self, surface):

        GLOW_CACHE.draw(
            surface,
            (self.x, self.y),
            20,
            self.colour,
            0.6
        )

        pygame.draw.circle(
            surface,
            self.colour,
            (int(self.x), int(self.y)),
            2
        )


class WaterReflection:

    def __init__(self, x, y, width, height, colour):

        self.x = x
        self.y = y

        self.width = width
        self.height = height

        self.colour = colour

        self.phase = random.random() * math.tau

        self.speed = random.uniform(0.5, 1.5)

    def update(self, dt):

        self.phase += self.speed * dt

    def draw(self, surface):

        offset = math.sin(self.phase) * 4

        pygame.draw.ellipse(
            surface,
            self.colour,
            (
                int(self.x + offset),
                int(self.y),
                self.width,
                self.height
            )
        )


class DreamLake:

    def __init__(self):

        self.water_y = int(HEIGHT * 0.70)

        self.water_height = HEIGHT - self.water_y

        self.ripples = []
        self.sparkles = []
        self.floating_lights = []
        self.reflections = []

        self.time = 0

        self.ripple_timer = 0

        self.create_water_details()

    def create_water_details(self):

        for _ in range(65):

            self.sparkles.append(
                WaterSparkle(
                    random.randint(0, WIDTH),
                    random.randint(self.water_y, HEIGHT)
                )
            )

        for _ in range(15):

            self.floating_lights.append(
                FloatingWaterLight()
            )

        for _ in range(30):

            self.reflections.append(
                WaterReflection(
                    random.randint(0, WIDTH),
                    random.randint(self.water_y, HEIGHT),
                    random.randint(15, 80),
                    random.randint(2, 5),
                    random.choice([
                        (85, 120, 180),
                        (105, 125, 190),
                        (125, 115, 175)
                    ])
                )
            )

    def create_ripple(self):

        self.ripples.append(
            WaterRipple(
                random.randint(0, WIDTH),
                random.randint(self.water_y, HEIGHT)
            )
        )

    def update(self, dt):

        self.time += dt

        self.ripple_timer += dt

        if self.ripple_timer > 1.2:

            self.ripple_timer = 0

            self.create_ripple()

        for ripple in self.ripples:
            ripple.update(dt)

        self.ripples = [
            ripple for ripple in self.ripples
            if ripple.active
        ]

        for sparkle in self.sparkles:
            sparkle.update(dt)

        for light in self.floating_lights:
            light.update(dt)

        for reflection in self.reflections:
            reflection.update(dt)

    def draw_water(self, surface):

        pygame.draw.rect(
            surface,
            (22, 35, 75),
            (
                0,
                self.water_y,
                WIDTH,
                self.water_height
            )
        )

        for y in range(self.water_y, HEIGHT, 8):

            wave = math.sin(
                self.time * 0.8 + y * 0.025
            )

            shade = int(5 + wave * 4)

            colour = (
                25 + shade,
                40 + shade,
                85 + shade * 2
            )

            pygame.draw.line(
                surface,
                colour,
                (0, y),
                (WIDTH, y),
                2
            )

    def draw_reflections(self, surface):

        for reflection in self.reflections:
            reflection.draw(surface)

        for sparkle in self.sparkles:
            sparkle.draw(surface)

        for ripple in self.ripples:
            ripple.draw(surface)

        for light in self.floating_lights:
            light.draw(surface)

    def draw(self, surface):

        self.draw_water(surface)

        self.draw_reflections(surface)


# ============================================================
#                WATERFALL AND STREAMS
# ============================================================

class Waterfall:

    def __init__(self, x, top_y, height, width=45):

        self.x = x
        self.top_y = top_y

        self.height = height
        self.width = width

        self.phase = random.random() * math.tau

        self.particles = []

    def update(self, dt):

        self.phase += dt * 4

        if random.random() < 0.3:

            self.particles.append([
                self.x + random.randint(-10, 10),
                self.top_y + random.randint(0, self.height)
            ])

        for particle in self.particles:

            particle[1] += 120 * dt

        self.particles = [
            particle for particle in self.particles
            if particle[1] < self.top_y + self.height
        ]

    def draw(self, surface):

        pygame.draw.rect(
            surface,
            (95, 145, 205),
            (
                self.x,
                self.top_y,
                self.width,
                self.height
            )
        )

        for i in range(4):

            x = self.x + i * self.width // 4

            wave = math.sin(
                self.phase + i
            ) * 4

            pygame.draw.line(
                surface,
                (175, 210, 255),
                (int(x + wave), self.top_y),
                (int(x + wave), self.top_y + self.height),
                2
            )

        for particle in self.particles:

            pygame.draw.circle(
                surface,
                (190, 220, 255),
                (int(particle[0]), int(particle[1])),
                2
            )


class WaterStream:

    def __init__(self, points):

        self.points = points

        self.phase = 0

    def update(self, dt):

        self.phase += dt

    def draw(self, surface):

        if len(self.points) < 2:
            return

        pygame.draw.lines(
            surface,
            (90, 145, 205),
            False,
            self.points,
            5
        )

        pygame.draw.lines(
            surface,
            (150, 190, 240),
            False,
            self.points,
            2
        )


# ============================================================
#                   WATER WORLD MANAGER
# ============================================================

class WaterWorld:

    def __init__(self):

        self.lake = DreamLake()

        self.waterfalls = [
            Waterfall(
                WIDTH * 0.12,
                HEIGHT * 0.30,
                180,
                35
            ),
            Waterfall(
                WIDTH * 0.88,
                HEIGHT * 0.35,
                150,
                30
            )
        ]

        self.streams = [
            WaterStream([
                (0, HEIGHT * 0.82),
                (WIDTH * 0.20, HEIGHT * 0.78),
                (WIDTH * 0.35, HEIGHT * 0.84),
                (WIDTH * 0.50, HEIGHT * 0.80)
            ])
        ]

    def update(self, dt):

        self.lake.update(dt)

        for waterfall in self.waterfalls:
            waterfall.update(dt)

        for stream in self.streams:
            stream.update(dt)

    def draw(self, surface):

        for waterfall in self.waterfalls:
            waterfall.draw(surface)

        for stream in self.streams:
            stream.draw(surface)

        self.lake.draw(surface)


WATER_WORLD = WaterWorld()

print("Enchanted Water Engine loaded.")
# ============================================================
# PART 10 - CLOUDS, WIND AND WEATHER SYSTEM
# ============================================================

class Cloud:
    def __init__(self, x, y, scale=1.0, speed=0.3):
        self.x = float(x)
        self.y = float(y)
        self.scale = scale
        self.speed = speed
        self.opacity = random.randint(90, 160)
        self.width = random.randint(100, 180) * scale
        self.height = random.randint(35, 65) * scale
        self.puffs = []

        for i in range(random.randint(5, 9)):
            px = random.uniform(-0.4, 0.4) * self.width
            py = random.uniform(-0.3, 0.3) * self.height
            radius = random.uniform(0.3, 0.55) * self.height
            self.puffs.append((px, py, radius))

    def update(self, wind, dt):
        self.x += (self.speed + wind) * dt

        if self.x - self.width > WIDTH:
            self.x = -self.width
            self.y = random.randint(30, HEIGHT // 2)

    def draw(self, surface, tint=(210, 220, 245)):
        cloud_surface = pygame.Surface(
            (int(self.width * 1.5), int(self.height * 2)),
            pygame.SRCALPHA
        )

        center_x = cloud_surface.get_width() // 2
        center_y = cloud_surface.get_height() // 2

        for px, py, radius in self.puffs:
            color = (*tint, self.opacity)
            pygame.draw.circle(
                cloud_surface,
                color,
                (int(center_x + px), int(center_y + py)),
                max(1, int(radius))
            )

        surface.blit(
            cloud_surface,
            (int(self.x - center_x), int(self.y - center_y))
        )


class CloudLayer:
    def __init__(self, count=14):
        self.clouds = []

        for i in range(count):
            cloud = Cloud(
                random.randint(0, WIDTH),
                random.randint(35, HEIGHT // 2),
                random.uniform(0.6, 1.4),
                random.uniform(0.1, 0.5)
            )
            self.clouds.append(cloud)

    def update(self, wind, dt):
        for cloud in self.clouds:
            cloud.update(wind, dt)

    def draw(self, surface, tint=(210, 220, 245)):
        for cloud in self.clouds:
            cloud.draw(surface, tint)


class WindParticle:
    def __init__(self):
        self.reset()

    def reset(self):
        self.x = random.randint(-100, WIDTH + 100)
        self.y = random.randint(0, HEIGHT)
        self.length = random.randint(12, 45)
        self.speed = random.uniform(100, 260)
        self.opacity = random.randint(25, 90)

    def update(self, wind, dt):
        self.x += (self.speed + wind * 100) * dt
        self.y += random.uniform(-5, 5) * dt

        if self.x > WIDTH + 60:
            self.reset()
            self.x = -60

    def draw(self, surface):
        end_x = self.x + self.length
        end_y = self.y

        pygame.draw.line(
            surface,
            (190, 210, 235),
            (int(self.x), int(self.y)),
            (int(end_x), int(end_y)),
            1
        )


class WindSystem:
    def __init__(self, particle_count=35):
        self.strength = 0.35
        self.target_strength = 0.35
        self.direction = 1
        self.timer = 0
        self.particles = [
            WindParticle() for _ in range(particle_count)
        ]

    def update(self, dt):
        self.timer += dt

        if self.timer > 8:
            self.timer = 0
            self.target_strength = random.uniform(0.1, 1.0)
            self.direction = random.choice([-1, 1])

        difference = self.target_strength - self.strength
        self.strength += difference * min(1, dt * 0.5)

        for particle in self.particles:
            particle.update(self.strength * self.direction, dt)

    def draw(self, surface):
        for particle in self.particles:
            particle.draw(surface)


class RainDrop:
    def __init__(self):
        self.reset()

    def reset(self):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(-HEIGHT, 0)
        self.speed = random.uniform(350, 650)
        self.length = random.randint(8, 18)

    def update(self, dt, wind):
        self.x += wind * 90 * dt
        self.y += self.speed * dt

        if self.y > HEIGHT:
            self.reset()

    def draw(self, surface):
        pygame.draw.line(
            surface,
            (150, 180, 220),
            (int(self.x), int(self.y)),
            (int(self.x - 3), int(self.y + self.length)),
            1
        )


class RainSystem:
    def __init__(self, amount=100):
        self.drops = [RainDrop() for _ in range(amount)]
        self.active = False
        self.intensity = 0.0

    def set_intensity(self, value):
        self.intensity = max(0.0, min(1.0, value))
        self.active = self.intensity > 0

    def update(self, dt, wind):
        if not self.active:
            return

        active_count = int(len(self.drops) * self.intensity)

        for drop in self.drops[:active_count]:
            drop.update(dt, wind)

    def draw(self, surface):
        if not self.active:
            return

        active_count = int(len(self.drops) * self.intensity)

        for drop in self.drops[:active_count]:
            drop.draw(surface)


class WeatherController:
    def __init__(self):
        self.weather = "clear"
        self.timer = 0
        self.change_interval = 35
        self.cloud_tint = (210, 220, 245)
        self.rain_target = 0.0

    def set_weather(self, weather):
        self.weather = weather

        if weather == "clear":
            self.rain_target = 0.0
            self.cloud_tint = (225, 230, 250)

        elif weather == "cloudy":
            self.rain_target = 0.0
            self.cloud_tint = (155, 170, 195)

        elif weather == "rain":
            self.rain_target = 0.8
            self.cloud_tint = (110, 125, 155)

        elif weather == "storm":
            self.rain_target = 1.0
            self.cloud_tint = (75, 85, 115)

    def update(self, dt):
        self.timer += dt

        if self.timer >= self.change_interval:
            self.timer = 0
            self.change_interval = random.randint(30, 55)

            self.set_weather(
                random.choice([
                    "clear",
                    "clear",
                    "cloudy",
                    "rain"
                ])
            )


class WeatherWorld:
    def __init__(self):
        self.clouds = CloudLayer(18)
        self.wind = WindSystem(35)
        self.rain = RainSystem(140)
        self.controller = WeatherController()
        self.rain_intensity = 0.0

    def update(self, dt):
        self.controller.update(dt)
        self.wind.update(dt)

        self.clouds.update(
            self.wind.strength * self.wind.direction,
            dt
        )

        difference = (
            self.controller.rain_target - self.rain_intensity
        )

        self.rain_intensity += difference * min(1, dt * 0.4)

        self.rain.set_intensity(self.rain_intensity)
        self.rain.update(dt, self.wind.strength)

    def draw_background(self, surface):
        self.clouds.draw(
            surface,
            self.controller.cloud_tint
        )

    def draw_foreground(self, surface):
        self.wind.draw(surface)
        self.rain.draw(surface)


WEATHER = WeatherWorld()

print("Cloud, Wind and Weather Engine loaded.")
# ============================================================
# PART 11 - MAGICAL LIGHTING AND DYNAMIC SHADOWS
# ============================================================

class MagicalLight:
    def __init__(self, x, y, radius=180, color=(160, 190, 255),
                 intensity=1.0, pulse=True):
        self.x = float(x)
        self.y = float(y)
        self.radius = radius
        self.color = color
        self.intensity = intensity
        self.base_intensity = intensity
        self.pulse = pulse
        self.phase = random.uniform(0, math.tau)
        self.speed = random.uniform(0.5, 1.5)

    def update(self, dt):
        self.phase += self.speed * dt

        if self.pulse:
            wave = (math.sin(self.phase) + 1) / 2
            self.intensity = self.base_intensity * (0.82 + wave * 0.18)

    def draw(self, surface):
        radius = max(1, int(self.radius))
        glow = pygame.Surface(
            (radius * 2, radius * 2),
            pygame.SRCALPHA
        )

        center = radius

        for i in range(8, 0, -1):
            current_radius = int(radius * i / 8)
            alpha = int(
                8 * self.intensity * (9 - i)
            )

            pygame.draw.circle(
                glow,
                (*self.color, min(255, alpha)),
                (center, center),
                current_radius
            )

        surface.blit(
            glow,
            (int(self.x - radius), int(self.y - radius))
        )


class LightBeam:
    def __init__(self, x, width, color=(255, 235, 190)):
        self.x = x
        self.width = width
        self.color = color
        self.phase = random.uniform(0, math.tau)
        self.speed = random.uniform(0.2, 0.5)
        self.alpha = random.randint(12, 30)

    def update(self, dt):
        self.phase += self.speed * dt
        self.alpha = 18 + int(
            10 * (math.sin(self.phase) + 1) / 2
        )

    def draw(self, surface):
        beam = pygame.Surface(
            (WIDTH, HEIGHT),
            pygame.SRCALPHA
        )

        points = [
            (self.x, 0),
            (self.x + self.width, 0),
            (self.x + self.width * 2, HEIGHT),
            (self.x - self.width, HEIGHT)
        ]

        pygame.draw.polygon(
            beam,
            (*self.color, self.alpha),
            points
        )

        surface.blit(beam, (0, 0))


class ShadowCaster:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.opacity = 65

    def draw(self, surface, offset=0):
        shadow = pygame.Surface(
            (int(self.width * 1.8), int(self.height)),
            pygame.SRCALPHA
        )

        pygame.draw.ellipse(
            shadow,
            (8, 12, 30, self.opacity),
            (0, 0, int(self.width * 1.8), int(self.height))
        )

        surface.blit(
            shadow,
            (
                int(self.x - self.width * 0.4 + offset),
                int(self.y)
            )
        )


class LightManagerAdvanced:
    def __init__(self):
        self.lights = []
        self.beams = []
        self.shadows = []
        self.ambient_color = (12, 15, 35)
        self.ambient_alpha = 35

    def add_light(self, light):
        self.lights.append(light)

    def add_beam(self, beam):
        self.beams.append(beam)

    def add_shadow(self, shadow):
        self.shadows.append(shadow)

    def clear_lights(self):
        self.lights.clear()

    def update(self, dt):
        for light in self.lights:
            light.update(dt)

        for beam in self.beams:
            beam.update(dt)

    def draw_beams(self, surface):
        for beam in self.beams:
            beam.draw(surface)

    def draw_lights(self, surface):
        for light in self.lights:
            light.draw(surface)

    def draw_shadows(self, surface):
        for shadow in self.shadows:
            shadow.draw(surface)

    def draw_ambient(self, surface):
        overlay = pygame.Surface(
            (WIDTH, HEIGHT),
            pygame.SRCALPHA
        )

        overlay.fill(
            (*self.ambient_color, self.ambient_alpha)
        )

        surface.blit(overlay, (0, 0))


class LightAtmosphere:
    def __init__(self):
        self.manager = LightManagerAdvanced()

        self.manager.add_light(
            MagicalLight(
                WIDTH * 0.5,
                HEIGHT * 0.25,
                240,
                (255, 220, 170),
                0.8
            )
        )

        self.manager.add_light(
            MagicalLight(
                WIDTH * 0.2,
                HEIGHT * 0.55,
                150,
                (130, 170, 255),
                0.7
            )
        )

        self.manager.add_light(
            MagicalLight(
                WIDTH * 0.8,
                HEIGHT * 0.65,
                170,
                (190, 130, 255),
                0.8
            )
        )

        self.manager.add_beam(
            LightBeam(
                WIDTH * 0.25,
                WIDTH * 0.12
            )
        )

        self.manager.add_beam(
            LightBeam(
                WIDTH * 0.65,
                WIDTH * 0.10,
                (190, 210, 255)
            )
        )

    def update(self, dt):
        self.manager.update(dt)

    def draw_background_effects(self, surface):
        self.manager.draw_ambient(surface)
        self.manager.draw_beams(surface)

    def draw_foreground_effects(self, surface):
        self.manager.draw_shadows(surface)
        self.manager.draw_lights(surface)


LIGHT_ATMOSPHERE = LightAtmosphere()

print("Magical Lighting Engine loaded.")
# ============================================================
# PART 12 - MAGICAL ENERGY, RUNES AND SPELL EFFECTS
# ============================================================

class EnergyOrb:
    def __init__(self, x, y, color=(150, 190, 255)):
        self.x = float(x)
        self.y = float(y)
        self.origin_x = self.x
        self.origin_y = self.y
        self.color = color
        self.radius = random.randint(4, 9)
        self.phase = random.uniform(0, math.tau)
        self.speed = random.uniform(0.8, 2.0)
        self.orbit = random.randint(15, 55)

    def update(self, dt):
        self.phase += self.speed * dt
        self.x = self.origin_x + math.cos(self.phase) * self.orbit
        self.y = self.origin_y + math.sin(self.phase) * self.orbit

    def draw(self, surface):
        pygame.draw.circle(
            surface,
            self.color,
            (int(self.x), int(self.y)),
            self.radius
        )

        pygame.draw.circle(
            surface,
            (235, 245, 255),
            (int(self.x), int(self.y)),
            max(1, self.radius // 2)
        )


class RuneParticle:
    def __init__(self, x, y, color):
        self.x = float(x)
        self.y = float(y)
        self.color = color
        self.life = random.uniform(1.0, 2.5)
        self.max_life = self.life
        self.vx = random.uniform(-35, 35)
        self.vy = random.uniform(-65, -15)
        self.radius = random.randint(2, 5)

    def update(self, dt):
        self.life -= dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy -= 8 * dt

    def draw(self, surface):
        if self.life <= 0:
            return

        alpha = int(
            255 * max(0, self.life / self.max_life)
        )

        pygame.draw.circle(
            surface,
            self.color,
            (int(self.x), int(self.y)),
            self.radius
        )


class Rune:
    def __init__(self, x, y, radius=45,
                 color=(170, 130, 255)):
        self.x = x
        self.y = y
        self.radius = radius
        self.color = color
        self.rotation = 0
        self.rotation_speed = 18
        self.phase = random.uniform(0, math.tau)
        self.particles = []
        self.active = True

    def update(self, dt):
        self.rotation += self.rotation_speed * dt
        self.phase += dt * 2

        if self.active and random.random() < 0.15:
            angle = random.uniform(0, math.tau)

            px = self.x + math.cos(angle) * self.radius
            py = self.y + math.sin(angle) * self.radius

            self.particles.append(
                RuneParticle(px, py, self.color)
            )

        for particle in self.particles[:]:
            particle.update(dt)

            if particle.life <= 0:
                self.particles.remove(particle)

    def draw(self, surface):
        if not self.active:
            return

        glow = pygame.Surface(
            (self.radius * 4, self.radius * 4),
            pygame.SRCALPHA
        )

        center = self.radius * 2

        pulse = 0.85 + 0.15 * math.sin(self.phase)

        current_radius = int(self.radius * pulse)

        pygame.draw.circle(
            glow,
            (*self.color, 45),
            (center, center),
            current_radius
        )

        pygame.draw.circle(
            glow,
            (*self.color, 150),
            (center, center),
            current_radius,
            2
        )

        points = []

        for i in range(6):
            angle = math.radians(
                self.rotation + i * 60
            )

            px = center + math.cos(angle) * current_radius
            py = center + math.sin(angle) * current_radius

            points.append((int(px), int(py)))

        pygame.draw.polygon(
            glow,
            (*self.color, 180),
            points,
            2
        )

        pygame.draw.circle(
            glow,
            (245, 235, 255, 200),
            (center, center),
            4
        )

        surface.blit(
            glow,
            (
                int(self.x - center),
                int(self.y - center)
            )
        )

        for particle in self.particles:
            particle.draw(surface)


class MagicCircle:
    def __init__(self, x, y, radius=100,
                 color=(150, 120, 255)):
        self.x = x
        self.y = y
        self.radius = radius
        self.color = color
        self.rotation = 0
        self.speed = 12
        self.pulse = 0
        self.active = True

    def update(self, dt):
        self.rotation += self.speed * dt
        self.pulse += dt * 2

    def draw(self, surface):
        if not self.active:
            return

        layer = pygame.Surface(
            (WIDTH, HEIGHT),
            pygame.SRCALPHA
        )

        pulse_radius = self.radius + math.sin(self.pulse) * 4

        pygame.draw.circle(
            layer,
            (*self.color, 170),
            (int(self.x), int(self.y)),
            int(pulse_radius),
            2
        )

        pygame.draw.circle(
            layer,
            (*self.color, 90),
            (int(self.x), int(self.y)),
            int(pulse_radius * 0.75),
            1
        )

        for i in range(12):
            angle = math.radians(
                self.rotation + i * 30
            )

            inner = pulse_radius * 0.78
            outer = pulse_radius

            start = (
                int(self.x + math.cos(angle) * inner),
                int(self.y + math.sin(angle) * inner)
            )

            end = (
                int(self.x + math.cos(angle) * outer),
                int(self.y + math.sin(angle) * outer)
            )

            pygame.draw.line(
                layer,
                (*self.color, 190),
                start,
                end,
                2
            )

        surface.blit(layer, (0, 0))


class MagicBurst:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.radius = 5
        self.life = 0.7
        self.max_life = self.life
        self.active = True

    def update(self, dt):
        self.life -= dt
        self.radius += 180 * dt

        if self.life <= 0:
            self.active = False

    def draw(self, surface):
        if not self.active:
            return

        alpha = int(
            180 * self.life / self.max_life
        )

        layer = pygame.Surface(
            (WIDTH, HEIGHT),
            pygame.SRCALPHA
        )

        pygame.draw.circle(
            layer,
            (*self.color, alpha),
            (int(self.x), int(self.y)),
            int(self.radius),
            3
        )

        surface.blit(layer, (0, 0))


class MagicSystem:
    def __init__(self):
        self.runes = []
        self.circles = []
        self.bursts = []
        self.orbs = []
        self.enabled = True

    def add_rune(self, x, y, radius=45, color=(170, 130, 255)):
        rune = Rune(x, y, radius, color)
        self.runes.append(rune)
        return rune

    def add_circle(self, x, y, radius=100,
                   color=(150, 120, 255)):
        circle = MagicCircle(x, y, radius, color)
        self.circles.append(circle)
        return circle

    def add_burst(self, x, y, color=(180, 150, 255)):
        self.bursts.append(
            MagicBurst(x, y, color)
        )

    def add_orb(self, x, y, color=(150, 190, 255)):
        self.orbs.append(
            EnergyOrb(x, y, color)
        )

    def update(self, dt):
        if not self.enabled:
            return

        for rune in self.runes:
            rune.update(dt)

        for circle in self.circles:
            circle.update(dt)

        for burst in self.bursts[:]:
            burst.update(dt)

            if not burst.active:
                self.bursts.remove(burst)

        for orb in self.orbs:
            orb.update(dt)

    def draw(self, surface):
        if not self.enabled:
            return

        for circle in self.circles:
            circle.draw(surface)

        for rune in self.runes:
            rune.draw(surface)

        for orb in self.orbs:
            orb.draw(surface)

        for burst in self.bursts:
            burst.draw(surface)


MAGIC = MagicSystem()

MAGIC.add_rune(
    WIDTH * 0.5,
    HEIGHT * 0.55,
    55,
    (175, 130, 255)
)

MAGIC.add_circle(
    WIDTH * 0.5,
    HEIGHT * 0.55,
    115,
    (120, 155, 255)
)

MAGIC.add_orb(
    WIDTH * 0.5,
    HEIGHT * 0.35,
    (210, 170, 255)
)

print("Magical Energy and Rune Engine loaded.")
# ============================================================
# PART 13 - CHARACTER SYSTEM AND ANIMATION ENGINE
# ============================================================

class CharacterAnimation:
    def __init__(self):
        self.time = 0
        self.blink_timer = random.uniform(2, 5)
        self.blink = 0
        self.breath = 0
        self.walk_phase = 0

    def update(self, dt):
        self.time += dt
        self.blink_timer -= dt

        if self.blink_timer <= 0:
            self.blink = 1
            self.blink_timer = random.uniform(2.5, 5)

        if self.blink > 0:
            self.blink -= dt * 5
            self.blink = max(0, self.blink)

        self.breath = math.sin(self.time * 2) * 2
        self.walk_phase += dt * 4

    def get_breath_offset(self):
        return self.breath

    def get_blink(self):
        return self.blink


class CharacterGlow:
    def __init__(self, color=(180, 150, 255)):
        self.color = color
        self.intensity = 0.5
        self.phase = random.uniform(0, math.tau)

    def update(self, dt):
        self.phase += dt
        self.intensity = (
            0.4 + 0.2 * math.sin(self.phase * 2)
        )

    def draw(self, surface, x, y, radius=65):
        glow = pygame.Surface(
            (radius * 2, radius * 2),
            pygame.SRCALPHA
        )

        center = radius

        for i in range(5, 0, -1):
            r = int(radius * i / 5)
            alpha = int(
                12 * self.intensity * (6 - i)
            )

            pygame.draw.circle(
                glow,
                (*self.color, alpha),
                (center, center),
                r
            )

        surface.blit(
            glow,
            (int(x - radius), int(y - radius))
        )


class Character:
    def __init__(
        self,
        name,
        x,
        y,
        color=(210, 190, 255),
        image_path=None
    ):
        self.name = name
        self.x = float(x)
        self.y = float(y)

        self.color = color
        self.image_path = image_path
        self.image = None

        self.scale = 1.0
        self.alpha = 255
        self.visible = True
        self.facing = 1

        self.animation = CharacterAnimation()
        self.glow = CharacterGlow(color)

        self.target_x = self.x
        self.target_y = self.y

        self.moving = False
        self.hover = 0

        self.load_image()

    def load_image(self):
        if not self.image_path:
            return

        try:
            self.image = pygame.image.load(
                self.image_path
            ).convert_alpha()

        except (pygame.error, FileNotFoundError):
            self.image = None
            print(
                "Character image not found:",
                self.image_path
            )

    def set_image(self, path):
        self.image_path = path
        self.load_image()

    def move_to(self, x, y):
        self.target_x = float(x)
        self.target_y = float(y)
        self.moving = True

    def update(self, dt):
        self.animation.update(dt)
        self.glow.update(dt)

        if self.moving:
            dx = self.target_x - self.x
            dy = self.target_y - self.y

            distance = math.hypot(dx, dy)

            if distance < 2:
                self.x = self.target_x
                self.y = self.target_y
                self.moving = False

            else:
                speed = 180 * dt

                self.x += dx / distance * speed
                self.y += dy / distance * speed

                self.facing = 1 if dx >= 0 else -1

        self.hover = math.sin(
            self.animation.time * 1.5
        ) * 3

    def draw_placeholder(self, surface):
        breath = self.animation.get_breath_offset()

        body_y = int(
            self.y + self.hover + breath
        )

        body_color = self.color

        pygame.draw.ellipse(
            surface,
            (20, 20, 40),
            (
                int(self.x - 25),
                body_y + 105,
                50,
                12
            )
        )

        pygame.draw.ellipse(
            surface,
            body_color,
            (
                int(self.x - 23),
                body_y + 28,
                46,
                82
            )
        )

        pygame.draw.circle(
            surface,
            body_color,
            (int(self.x), body_y + 10),
            20
        )

        pygame.draw.circle(
            surface,
            (35, 30, 50),
            (int(self.x - 7), body_y + 8),
            2
        )

        pygame.draw.circle(
            surface,
            (35, 30, 50),
            (int(self.x + 7), body_y + 8),
            2
        )

    def draw(self, surface):
        if not self.visible:
            return

        draw_y = self.y + self.hover

        self.glow.draw(
            surface,
            self.x,
            draw_y + 35,
            75
        )

        if self.image is not None:
            width = int(self.image.get_width() * self.scale)
            height = int(self.image.get_height() * self.scale)

            if width > 0 and height > 0:
                character_image = pygame.transform.smoothscale(
                    self.image,
                    (width, height)
                )

                if self.facing < 0:
                    character_image = pygame.transform.flip(
                        character_image,
                        True,
                        False
                    )

                character_image.set_alpha(self.alpha)

                surface.blit(
                    character_image,
                    (
                        int(self.x - width / 2),
                        int(draw_y - height / 2)
                    )
                )

        else:
            self.draw_placeholder(surface)


class Wing:
    def __init__(self, side=1):
        self.side = side
        self.phase = random.uniform(0, math.tau)
        self.angle = 0
        self.color = (245, 225, 190)

    def update(self, dt, flying=False):
        self.phase += dt * (7 if flying else 1.5)

        movement = math.sin(self.phase)

        self.angle = movement * (
            28 if flying else 8
        )

    def draw(self, surface, x, y, scale=1.0):
        wing_surface = pygame.Surface(
            (180, 130),
            pygame.SRCALPHA
        )

        center = (90, 65)

        points = [
            center,
            (25, 20),
            (5, 40),
            (35, 55),
            (12, 75),
            (60, 90),
            (90, 65)
        ]

        pygame.draw.polygon(
            wing_surface,
            (*self.color, 190),
            points
        )

        pygame.draw.polygon(
            wing_surface,
            (255, 250, 225, 220),
            points,
            2
        )

        rotated = pygame.transform.rotozoom(
            wing_surface,
            self.angle * self.side,
            scale
        )

        surface.blit(
            rotated,
            (
                int(x - rotated.get_width() / 2),
                int(y - rotated.get_height() / 2)
            )
        )


class IcarusCharacter(Character):
    def __init__(self, x, y, image_path=None):
        super().__init__(
            "Icarus",
            x,
            y,
            (245, 220, 190),
            image_path
        )

        self.wings = [
            Wing(-1),
            Wing(1)
        ]

        self.flying = False
        self.flight_height = 0
        self.fall_speed = 0
        self.feather_color = (250, 230, 200)

        self.glow = CharacterGlow(
            (255, 205, 155)
        )

    def begin_flight(self):
        self.flying = True
        self.fall_speed = -80

    def begin_descent(self):
        self.flying = True
        self.fall_speed = 65

    def update(self, dt):
        super().update(dt)

        for wing in self.wings:
            wing.update(dt, self.flying)

        if self.flying:
            self.y += self.fall_speed * dt
            self.flight_height += dt

    def draw(self, surface):
        if not self.visible:
            return

        wing_y = self.y + 30 + self.hover

        self.wings[0].draw(
            surface,
            self.x - 18,
            wing_y,
            0.9
        )

        self.wings[1].draw(
            surface,
            self.x + 18,
            wing_y,
            0.9
        )

        super().draw(surface)


class KrishnaCharacter(Character):
    def __init__(self, x, y, image_path=None):
        super().__init__(
            "Krishna",
            x,
            y,
            (160, 190, 255),
            image_path
        )

        self.glow = CharacterGlow(
            (120, 175, 255)
        )

        self.flute_visible = True
        self.peacock_feather = True

    def draw(self, surface):
        super().draw(surface)

        if not self.visible or self.image is not None:
            return

        if self.flute_visible:
            pygame.draw.line(
                surface,
                (220, 185, 110),
                (int(self.x - 32), int(self.y + 30)),
                (int(self.x + 32), int(self.y + 25)),
                4
            )

        if self.peacock_feather:
            pygame.draw.line(
                surface,
                (70, 180, 140),
                (int(self.x + 5), int(self.y - 15)),
                (int(self.x + 15), int(self.y - 43)),
                3
            )

            pygame.draw.circle(
                surface,
                (60, 160, 180),
                (int(self.x + 15), int(self.y - 43)),
                5
            )


class CharacterManager:
    def __init__(self):
        self.characters = {}
        self.active_character = None

    def add(self, character):
        self.characters[character.name.lower()] = character

        if self.active_character is None:
            self.active_character = character.name.lower()

    def get(self, name):
        return self.characters.get(name.lower())

    def set_active(self, name):
        if name.lower() in self.characters:
            self.active_character = name.lower()

    def update(self, dt):
        for character in self.characters.values():
            character.update(dt)

    def draw(self, surface):
        for character in self.characters.values():
            character.draw(surface)


CHARACTERS = CharacterManager()

ICARUS = IcarusCharacter(
    WIDTH * 0.38,
    HEIGHT * 0.55,
    "assets/images/icarus.png"
)

KRISHNA = KrishnaCharacter(
    WIDTH * 0.68,
    HEIGHT * 0.55,
    "assets/images/krishna.png"
)

CHARACTERS.add(ICARUS)
CHARACTERS.add(KRISHNA)

print("Character and Icarus Animation Engine loaded.")
# ============================================================
# PART 14 - DIALOGUE, EMOTIONS AND STORYTELLING
# ============================================================

class Emotion:
    NEUTRAL = "neutral"
    HAPPY = "happy"
    SAD = "sad"
    ANGRY = "angry"
    CURIOUS = "curious"
    DREAMY = "dreamy"
    WORRIED = "worried"
    SURPRISED = "surprised"


class CharacterMood:
    def __init__(self):
        self.current = Emotion.NEUTRAL
        self.target = Emotion.NEUTRAL
        self.transition = 0
        self.intensity = 1.0

    def set_emotion(self, emotion, intensity=1.0):
        self.target = emotion
        self.intensity = max(0.0, min(1.0, intensity))
        self.transition = 0

    def update(self, dt):
        if self.current != self.target:
            self.transition += dt

            if self.transition >= 0.35:
                self.current = self.target
                self.transition = 0


class DialogueLine:
    def __init__(self, speaker, text, emotion=Emotion.NEUTRAL,
                 duration=4.0):
        self.speaker = speaker
        self.text = text
        self.emotion = emotion
        self.duration = duration


class DialogueBox:
    def __init__(self):
        self.active = False
        self.speaker = ""
        self.full_text = ""
        self.visible_text = ""
        self.timer = 0
        self.duration = 4.0
        self.character_speed = 35
        self.text_progress = 0
        self.color = (230, 225, 255)

        self.background = pygame.Surface(
            (WIDTH - 100, 155),
            pygame.SRCALPHA
        )

    def show(self, speaker, text, duration=4.0,
             color=(230, 225, 255)):
        self.active = True
        self.speaker = speaker
        self.full_text = text
        self.visible_text = ""
        self.timer = 0
        self.duration = duration
        self.text_progress = 0
        self.color = color

    def update(self, dt):
        if not self.active:
            return

        self.timer += dt
        self.text_progress += self.character_speed * dt

        count = int(self.text_progress)
        self.visible_text = self.full_text[:count]

        if self.timer >= self.duration:
            self.active = False

    def draw(self, surface):
        if not self.active:
            return

        box = self.background
        box.fill((0, 0, 0, 0))

        pygame.draw.rect(
            box,
            (18, 15, 38, 220),
            box.get_rect(),
            border_radius=18
        )

        pygame.draw.rect(
            box,
            (160, 135, 230, 210),
            box.get_rect(),
            width=2,
            border_radius=18
        )

        surface.blit(
            box,
            (50, HEIGHT - 185)
        )

        speaker_font = pygame.font.Font(None, 34)
        text_font = pygame.font.Font(None, 29)

        speaker_surface = speaker_font.render(
            self.speaker,
            True,
            self.color
        )

        text_surface = text_font.render(
            self.visible_text,
            True,
            (240, 238, 255)
        )

        surface.blit(
            speaker_surface,
            (78, HEIGHT - 165)
        )

        surface.blit(
            text_surface,
            (78, HEIGHT - 115)
        )


class StoryNode:
    def __init__(self, node_id, speaker, text,
                 emotion=Emotion.NEUTRAL, next_node=None):
        self.node_id = node_id
        self.speaker = speaker
        self.text = text
        self.emotion = emotion
        self.next_node = next_node


class StorySequence:
    def __init__(self, name):
        self.name = name
        self.nodes = {}
        self.current_node = None
        self.finished = False

    def add_node(self, node):
        self.nodes[node.node_id] = node

        if self.current_node is None:
            self.current_node = node.node_id

    def start(self):
        if self.nodes:
            self.current_node = next(iter(self.nodes))
            self.finished = False

    def advance(self):
        if self.current_node not in self.nodes:
            self.finished = True
            return None

        node = self.nodes[self.current_node]

        if node.next_node is None:
            self.finished = True
            return node

        if node.next_node not in self.nodes:
            self.finished = True
            return node

        self.current_node = node.next_node
        return self.nodes[self.current_node]


class StoryManager:
    def __init__(self):
        self.stories = {}
        self.active_story = None

    def register(self, story):
        self.stories[story.name] = story

    def start(self, name):
        story = self.stories.get(name)

        if story is None:
            return None

        self.active_story = story
        story.start()

        return story.nodes.get(story.current_node)

    def advance(self):
        if self.active_story is None:
            return None

        return self.active_story.advance()


class CharacterDialogue:
    def __init__(self, character):
        self.character = character
        self.mood = CharacterMood()
        self.dialogues = []
        self.dialogue_index = 0

    def add_dialogue(self, text, emotion=Emotion.NEUTRAL):
        self.dialogues.append(
            DialogueLine(
                self.character.name,
                text,
                emotion
            )
        )

    def next_dialogue(self):
        if not self.dialogues:
            return None

        if self.dialogue_index >= len(self.dialogues):
            self.dialogue_index = 0

        line = self.dialogues[self.dialogue_index]
        self.dialogue_index += 1

        self.mood.set_emotion(line.emotion)

        return line

    def update(self, dt):
        self.mood.update(dt)


class DialogueManager:
    def __init__(self):
        self.box = DialogueBox()
        self.characters = {}
        self.current_line = None

    def register_character(self, character):
        self.characters[character.name.lower()] = (
            CharacterDialogue(character)
        )

    def say(self, speaker, text, emotion=Emotion.NEUTRAL,
            duration=4.0):
        self.current_line = DialogueLine(
            speaker,
            text,
            emotion,
            duration
        )

        self.box.show(
            speaker,
            text,
            duration
        )

        character_dialogue = self.characters.get(
            speaker.lower()
        )

        if character_dialogue:
            character_dialogue.mood.set_emotion(emotion)

    def update(self, dt):
        self.box.update(dt)

        for dialogue in self.characters.values():
            dialogue.update(dt)

    def draw(self, surface):
        self.box.draw(surface)


class ChoiceOption:
    def __init__(self, text, next_node):
        self.text = text
        self.next_node = next_node


class StoryChoice:
    def __init__(self, question):
        self.question = question
        self.options = []
        self.selected = 0
        self.active = False

    def add_option(self, text, next_node):
        self.options.append(
            ChoiceOption(text, next_node)
        )

    def move_selection(self, direction):
        if not self.options:
            return

        self.selected = (
            self.selected + direction
        ) % len(self.options)

    def confirm(self):
        if not self.options:
            return None

        self.active = False
        return self.options[self.selected].next_node

    def draw(self, surface):
        if not self.active:
            return

        font = pygame.font.Font(None, 30)

        question_surface = font.render(
            self.question,
            True,
            (245, 230, 255)
        )

        surface.blit(
            question_surface,
            (WIDTH // 2 - question_surface.get_width() // 2,
             HEIGHT // 2)
        )

        for i, option in enumerate(self.options):
            color = (
                (255, 220, 150)
                if i == self.selected
                else (210, 205, 235)
            )

            option_surface = font.render(
                option.text,
                True,
                color
            )

            surface.blit(
                option_surface,
                (WIDTH // 2 - option_surface.get_width() // 2,
                 HEIGHT // 2 + 45 + i * 38)
            )


# ------------------------------------------------------------
# CHARACTER DIALOGUE REGISTRATION
# ------------------------------------------------------------

DIALOGUE = DialogueManager()

DIALOGUE.register_character(ICARUS)
DIALOGUE.register_character(KRISHNA)

icarus_dialogue = DIALOGUE.characters["icarus"]

icarus_dialogue.add_dialogue(
    "The sky looks different from down here.",
    Emotion.DREAMY
)

icarus_dialogue.add_dialogue(
    "I wonder how many stars have watched me fall.",
    Emotion.CURIOUS
)

icarus_dialogue.add_dialogue(
    "Maybe falling isn't the end of every story.",
    Emotion.HOPEFUL if hasattr(Emotion, "HOPEFUL")
    else Emotion.DREAMY
)

krishna_dialogue = DIALOGUE.characters["krishna"]

krishna_dialogue.add_dialogue(
    "Even the quietest moments carry meaning.",
    Emotion.NEUTRAL
)

krishna_dialogue.add_dialogue(
    "The journey matters as much as the destination.",
    Emotion.DREAMY
)


# ------------------------------------------------------------
# INITIAL STORY SEQUENCE
# ------------------------------------------------------------

STORY = StoryManager()

icarus_story = StorySequence("icarus_intro")

icarus_story.add_node(
    StoryNode(
        "opening",
        "Icarus",
        "The wind is strangely gentle tonight.",
        Emotion.DREAMY,
        "question"
    )
)

icarus_story.add_node(
    StoryNode(
        "question",
        "Icarus",
        "Do you think the stars remember us?",
        Emotion.CURIOUS,
        "ending"
    )
)

icarus_story.add_node(
    StoryNode(
        "ending",
        "Icarus",
        "Then perhaps I will leave something worth remembering.",
        Emotion.HAPPY
    )
)

STORY.register(icarus_story)

print("Dialogue and Storytelling Engine loaded.")
# ============================================================
# PART 15 - INTERACTIVE WORLD AND PLAYER EXPLORATION
# ============================================================

class InteractionZone:
    def __init__(self, x, y, width, height, label):
        self.rect = pygame.Rect(x, y, width, height)
        self.label = label
        self.active = True
        self.hovered = False
        self.message = ""

    def contains(self, position):
        return self.rect.collidepoint(position)

    def update(self, position):
        self.hovered = (
            self.active and self.contains(position)
        )

    def draw(self, surface):
        if not self.active:
            return

        if self.hovered:
            pygame.draw.rect(
                surface,
                (190, 155, 255),
                self.rect,
                2,
                border_radius=8
            )


class Collectible:
    def __init__(self, x, y, name, color):
        self.x = float(x)
        self.y = float(y)
        self.name = name
        self.color = color
        self.collected = False
        self.phase = random.uniform(0, math.tau)
        self.radius = 10

    def update(self, dt):
        self.phase += dt * 2

    def draw(self, surface):
        if self.collected:
            return

        bob = math.sin(self.phase) * 5

        pygame.draw.circle(
            surface,
            self.color,
            (int(self.x), int(self.y + bob)),
            self.radius
        )

        pygame.draw.circle(
            surface,
            (255, 255, 255),
            (int(self.x), int(self.y + bob)),
            3
        )


class Inventory:
    def __init__(self):
        self.items = {}

    def add(self, name):
        self.items[name] = self.items.get(name, 0) + 1

    def remove(self, name):
        if self.items.get(name, 0) <= 0:
            return False

        self.items[name] -= 1

        if self.items[name] == 0:
            del self.items[name]

        return True

    def count(self, name):
        return self.items.get(name, 0)


class Player:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)

        self.speed = 220
        self.radius = 16

        self.velocity_x = 0
        self.velocity_y = 0

        self.facing = 1
        self.moving = False

        self.inventory = Inventory()
        self.animation_time = 0

        self.color = (235, 220, 255)

    def handle_input(self, keys, dt):
        dx = 0
        dy = 0

        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            dx -= 1

        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            dx += 1

        if keys[pygame.K_w] or keys[pygame.K_UP]:
            dy -= 1

        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            dy += 1

        if dx != 0 or dy != 0:
            length = math.hypot(dx, dy)

            dx /= length
            dy /= length

            self.moving = True
            self.animation_time += dt * 9

            if dx != 0:
                self.facing = 1 if dx > 0 else -1

        else:
            self.moving = False

        self.velocity_x = dx * self.speed
        self.velocity_y = dy * self.speed

        self.x += self.velocity_x * dt
        self.y += self.velocity_y * dt

        self.x = max(
            self.radius,
            min(WIDTH - self.radius, self.x)
        )

        self.y = max(
            self.radius,
            min(HEIGHT - self.radius, self.y)
        )

    def update(self, dt):
        if self.moving:
            self.animation_time += dt

    def draw(self, surface):
        bounce = 0

        if self.moving:
            bounce = math.sin(
                self.animation_time * 10
            ) * 3

        pygame.draw.ellipse(
            surface,
            (20, 18, 35),
            (
                int(self.x - 19),
                int(self.y + 12),
                38,
                10
            )
        )

        pygame.draw.circle(
            surface,
            self.color,
            (int(self.x), int(self.y + bounce)),
            self.radius
        )

        pygame.draw.circle(
            surface,
            (255, 255, 255),
            (int(self.x - 5), int(self.y - 4 + bounce)),
            3
        )

        pygame.draw.circle(
            surface,
            (255, 255, 255),
            (int(self.x + 5), int(self.y - 4 + bounce)),
            3
        )


class ExplorationCamera:
    def __init__(self):
        self.x = 0
        self.y = 0
        self.target_x = 0
        self.target_y = 0
        self.smoothness = 5

    def follow(self, target_x, target_y, dt):
        self.target_x = target_x - WIDTH / 2
        self.target_y = target_y - HEIGHT / 2

        factor = min(1, self.smoothness * dt)

        self.x += (self.target_x - self.x) * factor
        self.y += (self.target_y - self.y) * factor

    def apply(self, x, y):
        return (
            int(x - self.x),
            int(y - self.y)
        )


class ExplorationWorld:
    def __init__(self):
        self.player = Player(
            WIDTH // 2,
            HEIGHT // 2
        )

        self.camera = ExplorationCamera()
        self.collectibles = []
        self.zones = []

        self.interaction_distance = 75
        self.message = ""
        self.message_timer = 0

        self.create_world()

    def create_world(self):
        self.collectibles = [
            Collectible(
                WIDTH * 0.25,
                HEIGHT * 0.45,
                "Starlight",
                (180, 210, 255)
            ),
            Collectible(
                WIDTH * 0.72,
                HEIGHT * 0.35,
                "Dream Crystal",
                (205, 150, 255)
            ),
            Collectible(
                WIDTH * 0.50,
                HEIGHT * 0.78,
                "Golden Feather",
                (255, 220, 145)
            )
        ]

        self.zones = [
            InteractionZone(
                int(WIDTH * 0.30),
                int(HEIGHT * 0.25),
                90,
                90,
                "Ancient Tree"
            ),
            InteractionZone(
                int(WIDTH * 0.70),
                int(HEIGHT * 0.65),
                100,
                100,
                "Dream Lake"
            )
        ]

    def update(self, dt):
        keys = pygame.key.get_pressed()

        self.player.handle_input(keys, dt)
        self.player.update(dt)

        self.camera.follow(
            self.player.x,
            self.player.y,
            dt
        )

        for item in self.collectibles:
            item.update(dt)

            distance = math.hypot(
                self.player.x - item.x,
                self.player.y - item.y
            )

            if distance < 30 and not item.collected:
                item.collected = True
                self.player.inventory.add(item.name)

                self.message = (
                    "Collected: " + item.name
                )

                self.message_timer = 2.5

        for zone in self.zones:
            zone.update(
                (self.player.x, self.player.y)
            )

        if self.message_timer > 0:
            self.message_timer -= dt

    def interact(self):
        for zone in self.zones:
            distance = math.hypot(
                self.player.x - zone.rect.centerx,
                self.player.y - zone.rect.centery
            )

            if distance < self.interaction_distance:
                self.message = (
                    "You discovered: " + zone.label
                )

                self.message_timer = 3
                return zone.label

        return None

    def draw(self, surface):
        for item in self.collectibles:
            position = self.camera.apply(
                item.x,
                item.y
            )

            original_x = item.x
            original_y = item.y

            item.x, item.y = position
            item.draw(surface)

            item.x = original_x
            item.y = original_y

        for zone in self.zones:
            screen_rect = zone.rect.move(
                -int(self.camera.x),
                -int(self.camera.y)
            )

            pygame.draw.rect(
                surface,
                (150, 130, 210),
                screen_rect,
                2,
                border_radius=8
            )

        player_position = self.camera.apply(
            self.player.x,
            self.player.y
        )

        original_x = self.player.x
        original_y = self.player.y

        self.player.x, self.player.y = player_position
        self.player.draw(surface)

        self.player.x = original_x
        self.player.y = original_y

        if self.message_timer > 0:
            font = pygame.font.Font(None, 30)

            message_surface = font.render(
                self.message,
                True,
                (245, 230, 255)
            )

            surface.blit(
                message_surface,
                (
                    WIDTH // 2 - message_surface.get_width() // 2,
                    HEIGHT - 55
                )
            )


EXPLORATION = ExplorationWorld()

print("Interactive Exploration Engine loaded.")
# ============================================================
# PART 16 - MUSIC, AMBIENT AUDIO AND SOUND EFFECTS
# ============================================================

class AudioTrack:
    def __init__(self, name, path, volume=0.7):
        self.name = name
        self.path = path
        self.volume = volume
        self.sound = None
        self.loaded = False

        self.load()

    def load(self):
        try:
            self.sound = pygame.mixer.Sound(self.path)
            self.sound.set_volume(self.volume)
            self.loaded = True

        except (pygame.error, FileNotFoundError):
            self.sound = None
            self.loaded = False

    def play(self, loops=0):
        if self.sound and self.loaded:
            return self.sound.play(loops)

        return None

    def stop(self):
        if self.sound:
            self.sound.stop()

    def set_volume(self, volume):
        self.volume = max(0.0, min(1.0, volume))

        if self.sound:
            self.sound.set_volume(self.volume)


class AudioManager:
    def __init__(self):
        self.tracks = {}
        self.music_volume = 0.55
        self.effects_volume = 0.8
        self.ambient_volume = 0.45

        self.music_channel = None
        self.current_music = None

        self.enabled = True
        self.muted = False

        self.fade_volume = 1.0
        self.target_volume = 1.0

        self.crossfade_timer = 0

    def register(self, name, path, volume=0.7):
        self.tracks[name] = AudioTrack(
            name,
            path,
            volume
        )

    def get(self, name):
        return self.tracks.get(name)

    def play_sound(self, name, loops=0):
        if not self.enabled or self.muted:
            return None

        track = self.get(name)

        if track:
            return track.play(loops)

        return None

    def play_music(self, path, loops=-1):
        if not self.enabled or self.muted:
            return

        try:
            pygame.mixer.music.load(path)

            pygame.mixer.music.set_volume(
                self.music_volume
            )

            pygame.mixer.music.play(loops)

            self.current_music = path

        except (pygame.error, FileNotFoundError):
            print("Music file unavailable:", path)

    def stop_music(self):
        pygame.mixer.music.stop()
        self.current_music = None

    def pause_music(self):
        pygame.mixer.music.pause()

    def resume_music(self):
        if self.enabled and not self.muted:
            pygame.mixer.music.unpause()

    def set_music_volume(self, value):
        self.music_volume = max(
            0.0,
            min(1.0, value)
        )

        pygame.mixer.music.set_volume(
            self.music_volume
        )

    def set_effects_volume(self, value):
        self.effects_volume = max(
            0.0,
            min(1.0, value)
        )

    def mute(self):
        self.muted = True
        pygame.mixer.music.set_volume(0)

    def unmute(self):
        self.muted = False

        pygame.mixer.music.set_volume(
            self.music_volume
        )

    def update(self, dt):
        if self.crossfade_timer > 0:
            self.crossfade_timer -= dt

        difference = (
            self.target_volume - self.fade_volume
        )

        self.fade_volume += difference * min(
            1,
            dt * 2
        )

        if self.enabled and not self.muted:
            pygame.mixer.music.set_volume(
                self.music_volume * self.fade_volume
            )


class AmbientSound:
    def __init__(self, name, path, volume=0.4):
        self.name = name
        self.track = AudioTrack(
            name,
            path,
            volume
        )

        self.playing = False
        self.target_volume = volume
        self.current_volume = 0
        self.channel = None

    def start(self):
        if not self.track.loaded:
            return

        if not self.playing:
            self.channel = self.track.play(-1)
            self.playing = True

    def stop(self):
        if self.channel:
            self.channel.fadeout(700)

        self.playing = False

    def set_volume(self, value):
        self.target_volume = max(
            0.0,
            min(1.0, value)
        )

    def update(self, dt):
        difference = (
            self.target_volume - self.current_volume
        )

        self.current_volume += difference * min(
            1,
            dt * 2
        )

        if self.channel:
            self.channel.set_volume(
                self.current_volume
            )


class SoundEnvironment:
    def __init__(self):
        self.ambience = {}
        self.active_environment = None

    def register(self, name, path, volume=0.4):
        self.ambience[name] = AmbientSound(
            name,
            path,
            volume
        )

    def set_environment(self, name):
        if name not in self.ambience:
            return

        for key, sound in self.ambience.items():
            if key == name:
                sound.start()
                sound.set_volume(0.4)
            else:
                sound.set_volume(0.0)

        self.active_environment = name

    def update(self, dt):
        for sound in self.ambience.values():
            sound.update(dt)


class AudioSettings:
    def __init__(self, manager):
        self.manager = manager
        self.master_volume = 1.0
        self.music = 0.55
        self.effects = 0.8
        self.ambience = 0.45

    def set_master(self, value):
        self.master_volume = max(
            0,
            min(1, value)
        )

        self.manager.set_music_volume(
            self.music * self.master_volume
        )

    def set_music(self, value):
        self.music = max(0, min(1, value))

        self.manager.set_music_volume(
            self.music * self.master_volume
        )

    def set_effects(self, value):
        self.effects = max(0, min(1, value))

        self.manager.set_effects_volume(
            self.effects * self.master_volume
        )

    def set_ambience(self, value):
        self.ambience = max(0, min(1, value))


class AudioEvent:
    def __init__(self, name, sound_name, volume=1.0):
        self.name = name
        self.sound_name = sound_name
        self.volume = volume


class AudioEventManager:
    def __init__(self, manager):
        self.manager = manager
        self.events = {}

    def register_event(self, event):
        self.events[event.name] = event

    def trigger(self, name):
        event = self.events.get(name)

        if event is None:
            return

        track = self.manager.get(event.sound_name)

        if track and track.sound:
            track.sound.set_volume(
                self.manager.effects_volume * event.volume
            )

            self.manager.play_sound(event.sound_name)


# ------------------------------------------------------------
# AUDIO SYSTEM INITIALIZATION
# ------------------------------------------------------------

AUDIO = AudioManager()

AUDIO.register(
    "magic",
    "assets/audio/magic.wav",
    0.7
)

AUDIO.register(
    "collect",
    "assets/audio/collect.wav",
    0.8
)

AUDIO.register(
    "wind",
    "assets/audio/wind.wav",
    0.4
)

AUDIO.register(
    "water",
    "assets/audio/water.wav",
    0.5
)

AUDIO.register(
    "feather",
    "assets/audio/feather.wav",
    0.6
)

AUDIO_SETTINGS = AudioSettings(AUDIO)

SOUND_ENVIRONMENT = SoundEnvironment()

SOUND_ENVIRONMENT.register(
    "forest",
    "assets/audio/forest.wav",
    0.4
)

SOUND_ENVIRONMENT.register(
    "rain",
    "assets/audio/rain.wav",
    0.45
)

SOUND_ENVIRONMENT.register(
    "lake",
    "assets/audio/lake.wav",
    0.4
)

AUDIO_EVENTS = AudioEventManager(AUDIO)

AUDIO_EVENTS.register_event(
    AudioEvent("magic_cast", "magic", 0.9)
)

AUDIO_EVENTS.register_event(
    AudioEvent("item_collect", "collect", 1.0)
)

AUDIO_EVENTS.register_event(
    AudioEvent("wing_sound", "feather", 0.7)
)

print("Audio and Sound Environment Engine loaded.")
# ============================================================
# PART 17 - CINEMATIC CAMERA, TRANSITIONS AND CUTSCENES
# ============================================================

class CinematicCamera:
    def __init__(self):
        self.x = 0.0
        self.y = 0.0
        self.zoom = 1.0

        self.target_x = 0.0
        self.target_y = 0.0
        self.target_zoom = 1.0

        self.smoothing = 0.055
        self.zoom_smoothing = 0.035

        self.shake_strength = 0.0
        self.shake_duration = 0.0
        self.shake_timer = 0.0

        self.offset_x = 0.0
        self.offset_y = 0.0

        self.follow_target = None
        self.follow_enabled = False

        self.bounds = pygame.Rect(
            0, 0, WIDTH, HEIGHT
        )

    def follow(self, target):
        self.follow_target = target
        self.follow_enabled = True

    def stop_following(self):
        self.follow_enabled = False
        self.follow_target = None

    def move_to(self, x, y):
        self.target_x = float(x)
        self.target_y = float(y)

    def set_zoom(self, zoom):
        self.target_zoom = max(
            0.5,
            min(2.5, float(zoom))
        )

    def shake(self, strength=8, duration=0.35):
        self.shake_strength = strength
        self.shake_duration = duration
        self.shake_timer = duration

    def update(self, dt):
        if self.follow_enabled and self.follow_target:
            self.target_x = self.follow_target.x
            self.target_y = self.follow_target.y

        self.x += (
            self.target_x - self.x
        ) * min(1, self.smoothing * 60 * dt)

        self.y += (
            self.target_y - self.y
        ) * min(1, self.smoothing * 60 * dt)

        self.zoom += (
            self.target_zoom - self.zoom
        ) * min(1, self.zoom_smoothing * 60 * dt)

        self.offset_x = 0
        self.offset_y = 0

        if self.shake_timer > 0:
            self.shake_timer -= dt

            strength = (
                self.shake_strength *
                max(0, self.shake_timer /
                    max(0.001, self.shake_duration))
            )

            self.offset_x = random.uniform(
                -strength, strength
            )

            self.offset_y = random.uniform(
                -strength, strength
            )

    def world_to_screen(self, x, y):
        center_x = WIDTH / 2
        center_y = HEIGHT / 2

        sx = (
            (x - self.x) * self.zoom +
            center_x +
            self.offset_x
        )

        sy = (
            (y - self.y) * self.zoom +
            center_y +
            self.offset_y
        )

        return int(sx), int(sy)

    def screen_to_world(self, x, y):
        center_x = WIDTH / 2
        center_y = HEIGHT / 2

        wx = (
            (x - center_x - self.offset_x) /
            self.zoom + self.x
        )

        wy = (
            (y - center_y - self.offset_y) /
            self.zoom + self.y
        )

        return wx, wy


CINEMATIC_CAMERA = CinematicCamera()


# ------------------------------------------------------------
# SCREEN FADE TRANSITIONS
# ------------------------------------------------------------

class ScreenTransition:
    def __init__(self):
        self.alpha = 0
        self.color = (0, 0, 0)

        self.duration = 1.0
        self.timer = 0.0

        self.mode = "none"
        self.active = False

        self.callback = None

    def fade_out(self, duration=1.0, color=(0, 0, 0),
                 callback=None):
        self.alpha = 0
        self.color = color
        self.duration = max(0.01, duration)
        self.timer = 0
        self.mode = "out"
        self.active = True
        self.callback = callback

    def fade_in(self, duration=1.0, color=(0, 0, 0)):
        self.alpha = 255
        self.color = color
        self.duration = max(0.01, duration)
        self.timer = 0
        self.mode = "in"
        self.active = True
        self.callback = None

    def update(self, dt):
        if not self.active:
            return

        self.timer += dt

        progress = min(
            1.0,
            self.timer / self.duration
        )

        if self.mode == "out":
            self.alpha = int(255 * progress)

        elif self.mode == "in":
            self.alpha = int(255 * (1 - progress))

        if progress >= 1:
            self.active = False

            if self.mode == "out":
                self.alpha = 255

                if self.callback:
                    callback = self.callback
                    self.callback = None
                    callback()

            else:
                self.alpha = 0

            self.mode = "none"

    def draw(self, surface):
        if self.alpha <= 0:
            return

        overlay = pygame.Surface(
            (WIDTH, HEIGHT),
            pygame.SRCALPHA
        )

        overlay.fill((
            self.color[0],
            self.color[1],
            self.color[2],
            self.alpha
        ))

        surface.blit(overlay, (0, 0))


SCREEN_TRANSITION = ScreenTransition()


# ------------------------------------------------------------
# CINEMATIC LETTERBOX BARS
# ------------------------------------------------------------

class Letterbox:
    def __init__(self):
        self.height = 0
        self.target_height = 0
        self.speed = 420

    def show(self, height=75):
        self.target_height = height

    def hide(self):
        self.target_height = 0

    def update(self, dt):
        difference = (
            self.target_height - self.height
        )

        step = self.speed * dt

        if abs(difference) <= step:
            self.height = self.target_height
        else:
            self.height += (
                step if difference > 0 else -step
            )

    def draw(self, surface):
        h = int(self.height)

        if h <= 0:
            return

        pygame.draw.rect(
            surface,
            (0, 0, 0),
            (0, 0, WIDTH, h)
        )

        pygame.draw.rect(
            surface,
            (0, 0, 0),
            (0, HEIGHT - h, WIDTH, h)
        )


LETTERBOX = Letterbox()


# ------------------------------------------------------------
# CINEMATIC CAMERA MOVEMENT
# ------------------------------------------------------------

class CameraSequence:
    def __init__(self, camera):
        self.camera = camera
        self.steps = []
        self.current_step = 0
        self.elapsed = 0
        self.active = False

    def add_move(self, x, y, zoom=1.0, duration=2.0):
        self.steps.append({
            "x": x,
            "y": y,
            "zoom": zoom,
            "duration": max(0.01, duration)
        })

    def start(self):
        if not self.steps:
            return

        self.current_step = 0
        self.elapsed = 0
        self.active = True

        self._apply_step()

    def _apply_step(self):
        if self.current_step >= len(self.steps):
            self.active = False
            return

        step = self.steps[self.current_step]

        self.camera.move_to(
            step["x"],
            step["y"]
        )

        self.camera.set_zoom(
            step["zoom"]
        )

    def update(self, dt):
        if not self.active:
            return

        self.elapsed += dt

        step = self.steps[self.current_step]

        if self.elapsed >= step["duration"]:
            self.current_step += 1
            self.elapsed = 0

            self._apply_step()

    def stop(self):
        self.active = False
        self.steps.clear()
        self.current_step = 0


# ------------------------------------------------------------
# CUTSCENE TIMELINE
# ------------------------------------------------------------

class CutsceneAction:
    def __init__(self, duration, callback):
        self.duration = duration
        self.callback = callback
        self.elapsed = 0
        self.started = False
        self.finished = False

    def update(self, dt):
        if self.finished:
            return True

        if not self.started:
            self.started = True

            if self.callback:
                self.callback()

        self.elapsed += dt

        if self.elapsed >= self.duration:
            self.finished = True

        return self.finished


class Cutscene:
    def __init__(self, name="Untitled Cutscene"):
        self.name = name
        self.actions = []

        self.index = 0
        self.active = False
        self.completed = False

        self.on_complete = None

    def add_action(self, duration, callback):
        self.actions.append(
            CutsceneAction(duration, callback)
        )

    def start(self, on_complete=None):
        self.index = 0
        self.active = bool(self.actions)
        self.completed = False
        self.on_complete = on_complete

    def update(self, dt):
        if not self.active:
            return

        if self.index >= len(self.actions):
            self.finish()
            return

        action = self.actions[self.index]

        if action.update(dt):
            self.index += 1

            if self.index >= len(self.actions):
                self.finish()

    def finish(self):
        self.active = False
        self.completed = True

        if self.on_complete:
            callback = self.on_complete
            self.on_complete = None
            callback()

    def skip(self):
        if self.active:
            self.finish()


# ------------------------------------------------------------
# CINEMATIC EVENT MANAGER
# ------------------------------------------------------------

class CinematicManager:
    def __init__(self):
        self.camera = CINEMATIC_CAMERA
        self.transition = SCREEN_TRANSITION
        self.letterbox = LETTERBOX

        self.sequences = {}
        self.current_sequence = None

        self.cutscenes = {}
        self.current_cutscene = None

        self.enabled = True

    def add_sequence(self, name, sequence):
        self.sequences[name] = sequence

    def play_sequence(self, name):
        sequence = self.sequences.get(name)

        if sequence:
            self.current_sequence = sequence
            sequence.start()

    def add_cutscene(self, name, cutscene):
        self.cutscenes[name] = cutscene

    def play_cutscene(self, name):
        cutscene = self.cutscenes.get(name)

        if cutscene:
            self.current_cutscene = cutscene
            cutscene.start()
            self.letterbox.show()

    def stop_cutscene(self):
        if self.current_cutscene:
            self.current_cutscene.skip()

        self.current_cutscene = None
        self.letterbox.hide()

    def update(self, dt):
        if not self.enabled:
            return

        self.camera.update(dt)
        self.transition.update(dt)
        self.letterbox.update(dt)

        if self.current_sequence:
            self.current_sequence.update(dt)

            if not self.current_sequence.active:
                self.current_sequence = None

        if self.current_cutscene:
            self.current_cutscene.update(dt)

            if self.current_cutscene.completed:
                self.current_cutscene = None
                self.letterbox.hide()

    def draw(self, surface):
        self.letterbox.draw(surface)
        self.transition.draw(surface)


CINEMATICS = CinematicManager()


# ------------------------------------------------------------
# CINEMATIC PRESETS
# ------------------------------------------------------------

def cinematic_slow_zoom():
    CINEMATIC_CAMERA.set_zoom(1.25)


def cinematic_normal_view():
    CINEMATIC_CAMERA.set_zoom(1.0)


def cinematic_shake():
    CINEMATIC_CAMERA.shake(7, 0.4)


def cinematic_blackout():
    SCREEN_TRANSITION.fade_out(1.2)


def cinematic_reveal():
    SCREEN_TRANSITION.fade_in(1.5)


# ------------------------------------------------------------
# REGISTER A DREAM GARDEN CAMERA SEQUENCE
# ------------------------------------------------------------

GARDEN_CAMERA_SEQUENCE = CameraSequence(
    CINEMATIC_CAMERA
)

GARDEN_CAMERA_SEQUENCE.add_move(
    WIDTH * 0.5,
    HEIGHT * 0.5,
    1.0,
    3.0
)

GARDEN_CAMERA_SEQUENCE.add_move(
    WIDTH * 0.5,
    HEIGHT * 0.4,
    1.15,
    2.5
)

CINEMATICS.add_sequence(
    "garden_reveal",
    GARDEN_CAMERA_SEQUENCE
)


print("Cinematic Camera and Cutscene Engine loaded.")
# ============================================================
# PART 18 - WORLD EVENTS, QUESTS AND OBJECTIVES
# ============================================================

# ------------------------------------------------------------
# WORLD EVENT
# ------------------------------------------------------------

class WorldEvent:
    def __init__(self, name, description, duration=10):
        self.name = name
        self.description = description
        self.duration = duration

        self.timer = 0
        self.active = False
        self.completed = False

        self.on_start = None
        self.on_end = None

    def start(self):
        self.timer = 0
        self.active = True
        self.completed = False

        if self.on_start:
            self.on_start()

    def update(self, dt):
        if not self.active:
            return

        self.timer += dt

        if self.timer >= self.duration:
            self.finish()

    def finish(self):
        if not self.active:
            return

        self.active = False
        self.completed = True

        if self.on_end:
            self.on_end()


# ------------------------------------------------------------
# WORLD EVENT MANAGER
# ------------------------------------------------------------

class WorldEventManager:
    def __init__(self):
        self.events = {}
        self.current_event = None

        self.event_history = []
        self.random_events_enabled = True

        self.event_cooldown = 0
        self.cooldown_duration = 18

    def register(self, event):
        self.events[event.name] = event

    def start_event(self, name):
        event = self.events.get(name)

        if event is None:
            return False

        if self.current_event and self.current_event.active:
            return False

        event.start()
        self.current_event = event
        self.event_history.append(name)

        return True

    def update(self, dt):
        self.event_cooldown = max(
            0,
            self.event_cooldown - dt
        )

        if self.current_event:
            self.current_event.update(dt)

            if self.current_event.completed:
                self.current_event = None
                self.event_cooldown = self.cooldown_duration

    def get_active_description(self):
        if self.current_event:
            return self.current_event.description

        return "The garden rests peacefully."


WORLD_EVENTS = WorldEventManager()


# ------------------------------------------------------------
# QUEST OBJECTIVE
# ------------------------------------------------------------

class QuestObjective:
    def __init__(
        self,
        description,
        required=1
    ):
        self.description = description
        self.required = max(1, required)

        self.progress = 0
        self.completed = False

    def advance(self, amount=1):
        if self.completed:
            return

        self.progress = min(
            self.required,
            self.progress + amount
        )

        if self.progress >= self.required:
            self.completed = True

    def reset(self):
        self.progress = 0
        self.completed = False

    def get_progress_text(self):
        return (
            f"{self.description} "
            f"({self.progress}/{self.required})"
        )


# ------------------------------------------------------------
# QUEST
# ------------------------------------------------------------

class Quest:
    def __init__(
        self,
        name,
        description,
        reward=0
    ):
        self.name = name
        self.description = description
        self.reward = reward

        self.objectives = []

        self.active = False
        self.completed = False
        self.claimed = False

    def add_objective(self, objective):
        self.objectives.append(objective)

    def start(self):
        if self.completed:
            return

        self.active = True

    def update(self):
        if not self.active:
            return

        if not self.objectives:
            return

        if all(
            objective.completed
            for objective in self.objectives
        ):
            self.complete()

    def complete(self):
        self.active = False
        self.completed = True

    def claim_reward(self):
        if not self.completed or self.claimed:
            return 0

        self.claimed = True
        return self.reward

    def get_status(self):
        if self.completed:
            return "Completed"

        if self.active:
            return "In Progress"

        return "Not Started"


# ------------------------------------------------------------
# QUEST MANAGER
# ------------------------------------------------------------

class QuestManager:
    def __init__(self):
        self.quests = {}

        self.active_quest = None
        self.completed_quests = []

        self.total_rewards = 0

    def register(self, quest):
        self.quests[quest.name] = quest

    def start_quest(self, name):
        quest = self.quests.get(name)

        if quest is None:
            return False

        quest.start()
        self.active_quest = quest

        return True

    def update(self):
        for quest in self.quests.values():
            quest.update()

            if (
                quest.completed and
                quest.name not in self.completed_quests
            ):
                self.completed_quests.append(
                    quest.name
                )

    def claim_reward(self, name):
        quest = self.quests.get(name)

        if quest is None:
            return 0

        reward = quest.claim_reward()
        self.total_rewards += reward

        return reward

    def get_active_quests(self):
        return [
            quest
            for quest in self.quests.values()
            if quest.active
        ]


QUESTS = QuestManager()


# ------------------------------------------------------------
# OBJECTIVE TRACKER
# ------------------------------------------------------------

class ObjectiveTracker:
    def __init__(self):
        self.current_objective = ""
        self.visible = True

        self.fade = 255
        self.target_fade = 255

        self.font = None

    def set_objective(self, text):
        self.current_objective = text
        self.visible = True
        self.target_fade = 255

    def hide(self):
        self.target_fade = 0

    def show(self):
        self.target_fade = 255

    def update(self, dt):
        difference = self.target_fade - self.fade

        self.fade += difference * min(
            1,
            dt * 5
        )

    def draw(self, surface):
        if not self.visible or not self.current_objective:
            return

        if self.font is None:
            self.font = pygame.font.SysFont(
                "arial",
                20
            )

        text_surface = self.font.render(
            self.current_objective,
            True,
            (240, 230, 255)
        )

        text_surface.set_alpha(
            int(self.fade)
        )

        panel = pygame.Surface(
            (
                text_surface.get_width() + 30,
                text_surface.get_height() + 20
            ),
            pygame.SRCALPHA
        )

        panel.fill((20, 15, 40, 175))

        surface.blit(
            panel,
            (20, 20)
        )

        surface.blit(
            text_surface,
            (35, 30)
        )


OBJECTIVE_TRACKER = ObjectiveTracker()


# ------------------------------------------------------------
# QUEST NOTIFICATION
# ------------------------------------------------------------

class QuestNotification:
    def __init__(self):
        self.message = ""
        self.timer = 0
        self.duration = 3.5

        self.alpha = 0
        self.font = pygame.font.SysFont(
            "arial",
            23
        )

    def show(self, message):
        self.message = message
        self.timer = self.duration
        self.alpha = 255

    def update(self, dt):
        if self.timer > 0:
            self.timer -= dt

            if self.timer < 0.8:
                self.alpha = int(
                    255 * max(0, self.timer / 0.8)
                )

        else:
            self.alpha = 0

    def draw(self, surface):
        if self.alpha <= 0 or not self.message:
            return

        rendered = self.font.render(
            self.message,
            True,
            (255, 235, 190)
        )

        rendered.set_alpha(self.alpha)

        x = WIDTH // 2 - rendered.get_width() // 2
        y = HEIGHT - 85

        surface.blit(rendered, (x, y))


QUEST_NOTIFICATION = QuestNotification()


# ------------------------------------------------------------
# COLLECTIBLE QUEST COUNTER
# ------------------------------------------------------------

class CollectionCounter:
    def __init__(self):
        self.items = {}
        self.total_collected = 0

    def register_item(self, name, amount=0):
        self.items[name] = max(0, amount)

    def collect(self, name, amount=1):
        if name not in self.items:
            self.items[name] = 0

        self.items[name] += amount
        self.total_collected += amount

    def get_amount(self, name):
        return self.items.get(name, 0)

    def get_total(self):
        return self.total_collected

    def reset(self):
        for name in self.items:
            self.items[name] = 0

        self.total_collected = 0


COLLECTION_COUNTER = CollectionCounter()


# ------------------------------------------------------------
# QUEST AND EVENT WORLD CONTROLLER
# ------------------------------------------------------------

class QuestWorldController:
    def __init__(self):
        self.quest_manager = QUESTS
        self.event_manager = WORLD_EVENTS

        self.objective_tracker = OBJECTIVE_TRACKER
        self.notification = QUEST_NOTIFICATION

        self.counter = COLLECTION_COUNTER

        self.time_elapsed = 0

    def update(self, dt):
        self.time_elapsed += dt

        self.event_manager.update(dt)
        self.quest_manager.update()

        self.objective_tracker.update(dt)
        self.notification.update(dt)

    def draw(self, surface):
        self.objective_tracker.draw(surface)
        self.notification.draw(surface)

    def announce(self, message):
        self.notification.show(message)

    def set_objective(self, message):
        self.objective_tracker.set_objective(message)


QUEST_WORLD = QuestWorldController()


# ------------------------------------------------------------
# REGISTER ETERNAL BLOOM QUESTS
# ------------------------------------------------------------

GARDEN_QUEST = Quest(
    "The First Bloom",
    "Discover the forgotten beauty of the garden.",
    reward=10
)

GARDEN_QUEST.add_objective(
    QuestObjective(
        "Collect glowing petals",
        required=5
    )
)

GARDEN_QUEST.add_objective(
    QuestObjective(
        "Discover magical energy",
        required=1
    )
)

QUESTS.register(GARDEN_QUEST)


ICARUS_QUEST = Quest(
    "Wings of Icarus",
    "Follow the falling light and discover its story.",
    reward=20
)

ICARUS_QUEST.add_objective(
    QuestObjective(
        "Find the fallen feather",
        required=1
    )
)

QUESTS.register(ICARUS_QUEST)


KRISHNA_QUEST = Quest(
    "A Melody in the Garden",
    "Discover the mysterious music of the garden.",
    reward=20
)

KRISHNA_QUEST.add_objective(
    QuestObjective(
        "Discover Krishna's melody",
        required=1
    )
)

QUESTS.register(KRISHNA_QUEST)


# ------------------------------------------------------------
# REGISTER WORLD EVENTS
# ------------------------------------------------------------

BLOOM_EVENT = WorldEvent(
    "Eternal Bloom",
    "The flowers awaken with magical light.",
    duration=15
)

NIGHT_EVENT = WorldEvent(
    "Starlit Night",
    "The stars illuminate the forgotten garden.",
    duration=20
)

RAIN_EVENT = WorldEvent(
    "Dream Rain",
    "Soft rain falls across the enchanted world.",
    duration=18
)

WORLD_EVENTS.register(BLOOM_EVENT)
WORLD_EVENTS.register(NIGHT_EVENT)
WORLD_EVENTS.register(RAIN_EVENT)


# ------------------------------------------------------------
# INITIAL OBJECTIVE
# ------------------------------------------------------------

OBJECTIVE_TRACKER.set_objective(
    "Explore the garden and discover its secrets."
)

print("World Events and Quest Engine loaded.")
# ============================================================
# PART 19 - MAIN MENU, HUD, SETTINGS AND GAME INTERFACE
# ============================================================

# ------------------------------------------------------------
# UI COLORS
# ------------------------------------------------------------

UI_WHITE = (245, 240, 255)
UI_PURPLE = (160, 125, 230)
UI_DARK = (20, 15, 38)
UI_GOLD = (255, 215, 145)
UI_PINK = (255, 165, 210)
UI_BLUE = (140, 190, 255)


# ------------------------------------------------------------
# UI BUTTON
# ------------------------------------------------------------

class UIButton:
    def __init__(
        self,
        x,
        y,
        width,
        height,
        text,
        callback=None
    ):
        self.rect = pygame.Rect(
            x, y, width, height
        )

        self.text = text
        self.callback = callback

        self.hovered = False
        self.enabled = True

        self.font = pygame.font.SysFont(
            "arial",
            23,
            bold=True
        )

    def update(self, mouse_position):
        self.hovered = (
            self.rect.collidepoint(mouse_position)
        )

    def handle_event(self, event):
        if not self.enabled:
            return

        if (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.rect.collidepoint(event.pos)
        ):
            if self.callback:
                self.callback()

    def draw(self, surface):
        if self.hovered:
            color = (105, 75, 160)
        else:
            color = (55, 40, 90)

        if not self.enabled:
            color = (65, 65, 75)

        pygame.draw.rect(
            surface,
            color,
            self.rect,
            border_radius=13
        )

        pygame.draw.rect(
            surface,
            UI_PURPLE,
            self.rect,
            width=2,
            border_radius=13
        )

        rendered = self.font.render(
            self.text,
            True,
            UI_WHITE
        )

        surface.blit(
            rendered,
            (
                self.rect.centerx -
                rendered.get_width() // 2,
                self.rect.centery -
                rendered.get_height() // 2
            )
        )


# ------------------------------------------------------------
# UI PANEL
# ------------------------------------------------------------

class UIPanel:
    def __init__(
        self,
        x,
        y,
        width,
        height,
        title=""
    ):
        self.rect = pygame.Rect(
            x, y, width, height
        )

        self.title = title

        self.title_font = pygame.font.SysFont(
            "arial",
            25,
            bold=True
        )

    def draw(self, surface):
        panel = pygame.Surface(
            self.rect.size,
            pygame.SRCALPHA
        )

        panel.fill((18, 13, 38, 215))

        surface.blit(
            panel,
            self.rect.topleft
        )

        pygame.draw.rect(
            surface,
            (145, 115, 210),
            self.rect,
            width=2,
            border_radius=12
        )

        if self.title:
            title = self.title_font.render(
                self.title,
                True,
                UI_GOLD
            )

            surface.blit(
                title,
                (
                    self.rect.x + 18,
                    self.rect.y + 12
                )
            )


# ------------------------------------------------------------
# GAME SETTINGS
# ------------------------------------------------------------

class GameSettings:
    def __init__(self):
        self.master_volume = 0.8
        self.music_volume = 0.7
        self.effects_volume = 0.8

        self.fullscreen = False
        self.show_fps = True
        self.show_particles = True

        self.camera_shake = True
        self.screen_effects = True

        self.text_size = 1.0

    def set_master_volume(self, value):
        self.master_volume = max(
            0, min(1, value)
        )

    def set_music_volume(self, value):
        self.music_volume = max(
            0, min(1, value)
        )

    def set_effects_volume(self, value):
        self.effects_volume = max(
            0, min(1, value)
        )

    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen

    def toggle_fps(self):
        self.show_fps = not self.show_fps

    def toggle_particles(self):
        self.show_particles = not self.show_particles

    def toggle_camera_shake(self):
        self.camera_shake = not self.camera_shake

    def toggle_screen_effects(self):
        self.screen_effects = not self.screen_effects


SETTINGS = GameSettings()


# ------------------------------------------------------------
# GAME HUD
# ------------------------------------------------------------

class GameHUD:
    def __init__(self):
        self.font = pygame.font.SysFont(
            "arial",
            19
        )

        self.small_font = pygame.font.SysFont(
            "arial",
            15
        )

        self.visible = True
        self.show_location = True

        self.location_name = "The Dream Garden"

        self.notification = ""

    def set_location(self, name):
        self.location_name = name

    def set_notification(self, message):
        self.notification = message

    def draw(self, surface):
        if not self.visible:
            return

        if self.show_location:
            location = self.font.render(
                self.location_name,
                True,
                UI_WHITE
            )

            surface.blit(
                location,
                (
                    WIDTH - location.get_width() - 25,
                    22
                )
            )

        petals = COLLECTION_COUNTER.get_amount(
            "Glowing Petals"
        )

        counter_text = self.font.render(
            f"Glowing Petals: {petals}",
            True,
            UI_PINK
        )

        surface.blit(
            counter_text,
            (25, HEIGHT - 42)
        )

        if self.notification:
            message = self.small_font.render(
                self.notification,
                True,
                UI_GOLD
            )

            surface.blit(
                message,
                (
                    WIDTH // 2 -
                    message.get_width() // 2,
                    30
                )
            )


GAME_HUD = GameHUD()


# ------------------------------------------------------------
# MAIN MENU
# ------------------------------------------------------------

class MainMenu:
    def __init__(self):
        self.active = True

        self.title_font = pygame.font.SysFont(
            "arial",
            66,
            bold=True
        )

        self.subtitle_font = pygame.font.SysFont(
            "arial",
            22
        )

        self.buttons = []

        self.start_callback = None
        self.settings_callback = None
        self.quit_callback = None

        self.create_buttons()

    def create_buttons(self):
        center = WIDTH // 2

        self.buttons = [
            UIButton(
                center - 125,
                330,
                250,
                55,
                "Begin Journey",
                self.start_game
            ),

            UIButton(
                center - 125,
                400,
                250,
                55,
                "Settings",
                self.open_settings
            ),

            UIButton(
                center - 125,
                470,
                250,
                55,
                "Exit",
                self.quit_game
            )
        ]

    def start_game(self):
        self.active = False

        if self.start_callback:
            self.start_callback()

    def open_settings(self):
        if self.settings_callback:
            self.settings_callback()

    def quit_game(self):
        if self.quit_callback:
            self.quit_callback()

    def update(self, mouse_position):
        for button in self.buttons:
            button.update(mouse_position)

    def handle_event(self, event):
        for button in self.buttons:
            button.handle_event(event)

    def draw(self, surface):
        overlay = pygame.Surface(
            (WIDTH, HEIGHT),
            pygame.SRCALPHA
        )

        overlay.fill((10, 5, 25, 155))
        surface.blit(overlay, (0, 0))

        title = self.title_font.render(
            "ETERNAL BLOOM",
            True,
            (225, 195, 255)
        )

        surface.blit(
            title,
            (
                WIDTH // 2 -
                title.get_width() // 2,
                145
            )
        )

        subtitle = self.subtitle_font.render(
            "A journey through a forgotten dream",
            True,
            UI_WHITE
        )

        surface.blit(
            subtitle,
            (
                WIDTH // 2 -
                subtitle.get_width() // 2,
                235
            )
        )

        for button in self.buttons:
            button.draw(surface)


MAIN_MENU = MainMenu()


# ------------------------------------------------------------
# PAUSE MENU
# ------------------------------------------------------------

class PauseMenu:
    def __init__(self):
        self.active = False

        self.title_font = pygame.font.SysFont(
            "arial",
            48,
            bold=True
        )

        self.buttons = []

        self.resume_callback = None
        self.menu_callback = None

        self.create_buttons()

    def create_buttons(self):
        center = WIDTH // 2

        self.buttons = [
            UIButton(
                center - 110,
                340,
                220,
                55,
                "Resume",
                self.resume
            ),

            UIButton(
                center - 110,
                410,
                220,
                55,
                "Main Menu",
                self.return_to_menu
            )
        ]

    def resume(self):
        self.active = False

        if self.resume_callback:
            self.resume_callback()

    def return_to_menu(self):
        self.active = False

        if self.menu_callback:
            self.menu_callback()

    def update(self, mouse_position):
        if not self.active:
            return

        for button in self.buttons:
            button.update(mouse_position)

    def handle_event(self, event):
        if not self.active:
            return

        for button in self.buttons:
            button.handle_event(event)

    def draw(self, surface):
        if not self.active:
            return

        overlay = pygame.Surface(
            (WIDTH, HEIGHT),
            pygame.SRCALPHA
        )

        overlay.fill((5, 5, 20, 190))
        surface.blit(overlay, (0, 0))

        title = self.title_font.render(
            "PAUSED",
            True,
            UI_WHITE
        )

        surface.blit(
            title,
            (
                WIDTH // 2 -
                title.get_width() // 2,
                240
            )
        )

        for button in self.buttons:
            button.draw(surface)


PAUSE_MENU = PauseMenu()


# ------------------------------------------------------------
# INVENTORY INTERFACE
# ------------------------------------------------------------

class InventoryUI:
    def __init__(self):
        self.visible = False

        self.panel = UIPanel(
            WIDTH // 2 - 260,
            HEIGHT // 2 - 190,
            520,
            380,
            "Dream Inventory"
        )

        self.font = pygame.font.SysFont(
            "arial",
            21
        )

    def toggle(self):
        self.visible = not self.visible

    def draw(self, surface):
        if not self.visible:
            return

        self.panel.draw(surface)

        items = COLLECTION_COUNTER.items

        y = self.panel.rect.y + 75

        for name, amount in items.items():
            text = self.font.render(
                f"{name}: {amount}",
                True,
                UI_WHITE
            )

            surface.blit(
                text,
                (self.panel.rect.x + 25, y)
            )

            y += 38


INVENTORY_UI = InventoryUI()


# ------------------------------------------------------------
# QUEST INTERFACE
# ------------------------------------------------------------

class QuestUI:
    def __init__(self):
        self.visible = False

        self.panel = UIPanel(
            WIDTH // 2 - 280,
            HEIGHT // 2 - 210,
            560,
            420,
            "Journal of Forgotten Dreams"
        )

        self.font = pygame.font.SysFont(
            "arial",
            18
        )

    def toggle(self):
        self.visible = not self.visible

    def draw(self, surface):
        if not self.visible:
            return

        self.panel.draw(surface)

        y = self.panel.rect.y + 65

        for quest in QUESTS.quests.values():
            title = self.font.render(
                quest.name,
                True,
                UI_GOLD
            )

            surface.blit(
                title,
                (self.panel.rect.x + 22, y)
            )

            y += 28

            for objective in quest.objectives:
                line = self.font.render(
                    objective.get_progress_text(),
                    True,
                    UI_WHITE
                )

                surface.blit(
                    line,
                    (self.panel.rect.x + 35, y)
                )

                y += 24

            y += 12

            if y > self.panel.rect.bottom - 35:
                break


QUEST_UI = QuestUI()


# ------------------------------------------------------------
# SETTINGS MENU
# ------------------------------------------------------------

class SettingsMenu:
    def __init__(self):
        self.visible = False

        self.panel = UIPanel(
            WIDTH // 2 - 240,
            HEIGHT // 2 - 180,
            480,
            360,
            "Settings"
        )

        self.font = pygame.font.SysFont(
            "arial",
            19
        )

        self.buttons = []

        self.create_buttons()

    def create_buttons(self):
        x = self.panel.rect.x + 45
        y = self.panel.rect.y + 85

        self.buttons = [
            UIButton(
                x, y, 390, 42,
                "Toggle FPS"
            ),

            UIButton(
                x, y + 55, 390, 42,
                "Toggle Particles"
            ),

            UIButton(
                x, y + 110, 390, 42,
                "Toggle Camera Shake"
            ),

            UIButton(
                x, y + 165, 390, 42,
                "Toggle Screen Effects"
            )
        ]

        self.buttons[0].callback = SETTINGS.toggle_fps
        self.buttons[1].callback = SETTINGS.toggle_particles
        self.buttons[2].callback = SETTINGS.toggle_camera_shake
        self.buttons[3].callback = SETTINGS.toggle_screen_effects

    def toggle(self):
        self.visible = not self.visible

    def update(self, mouse_position):
        if self.visible:
            for button in self.buttons:
                button.update(mouse_position)

    def handle_event(self, event):
        if not self.visible:
            return

        for button in self.buttons:
            button.handle_event(event)

    def draw(self, surface):
        if not self.visible:
            return

        self.panel.draw(surface)

        for button in self.buttons:
            button.draw(surface)


SETTINGS_MENU = SettingsMenu()


# ------------------------------------------------------------
# USER INTERFACE MANAGER
# ------------------------------------------------------------

class UIManager:
    def __init__(self):
        self.menu = MAIN_MENU
        self.pause = PAUSE_MENU

        self.hud = GAME_HUD
        self.inventory = INVENTORY_UI
        self.quests = QUEST_UI
        self.settings = SETTINGS_MENU

        self.show_hud = True

    def update(self, mouse_position):
        self.menu.update(mouse_position)
        self.pause.update(mouse_position)
        self.settings.update(mouse_position)

    def handle_event(self, event):
        if self.menu.active:
            self.menu.handle_event(event)
            return

        if self.settings.visible:
            self.settings.handle_event(event)
            return

        if self.pause.active:
            self.pause.handle_event(event)

    def draw_game_ui(self, surface):
        if self.show_hud:
            self.hud.draw(surface)

        QUEST_WORLD.draw(surface)

        self.inventory.draw(surface)
        self.quests.draw(surface)

        self.settings.draw(surface)
        self.pause.draw(surface)

    def draw_menu(self, surface):
        if self.menu.active:
            self.menu.draw(surface)


UI_MANAGER = UIManager()


# ------------------------------------------------------------
# UI INPUT SHORTCUTS
# ------------------------------------------------------------

def toggle_inventory():
    INVENTORY_UI.toggle()


def toggle_quest_journal():
    QUEST_UI.toggle()


def toggle_settings():
    SETTINGS_MENU.toggle()


def toggle_pause():
    if MAIN_MENU.active:
        return

    if SETTINGS_MENU.visible:
        return

    PAUSE_MENU.active = not PAUSE_MENU.active


# ------------------------------------------------------------
# INITIAL INVENTORY ITEMS
# ------------------------------------------------------------

COLLECTION_COUNTER.register_item(
    "Glowing Petals",
    0
)

COLLECTION_COUNTER.register_item(
    "Ancient Feathers",
    0
)

COLLECTION_COUNTER.register_item(
    "Magical Orbs",
    0
)

COLLECTION_COUNTER.register_item(
    "Dream Fragments",
    0
)


print("Main Menu, HUD and Interface Engine loaded.")
# ============================================================
# PART 20 - FINAL INTEGRATION AND GAME STARTUP
# ETERNAL BLOOM
# ============================================================

# ------------------------------------------------------------
# FINAL GAME CONFIGURATION
# ------------------------------------------------------------

GAME_RUNNING = True
GAME_STATE = "menu"

FINAL_CLOCK = pygame.time.Clock()

FINAL_FPS = 60

GAME_TIME = 0.0

SHOW_DEBUG = False


# ------------------------------------------------------------
# SAFE SYSTEM CALLS
# ------------------------------------------------------------

def safe_update(system, dt):
    if system is None:
        return

    method = getattr(system, "update", None)

    if callable(method):
        try:
            method(dt)
        except TypeError:
            try:
                method()
            except Exception as error:
                print("Update warning:", error)
        except Exception as error:
            print("Update warning:", error)


def safe_draw(system, surface):
    if system is None:
        return

    method = getattr(system, "draw", None)

    if callable(method):
        try:
            method(surface)
        except Exception as error:
            print("Draw warning:", error)


def safe_event(system, event):
    if system is None:
        return

    method = getattr(system, "handle_event", None)

    if callable(method):
        try:
            method(event)
        except Exception as error:
            print("Input warning:", error)


# ------------------------------------------------------------
# FINAL SYSTEM REGISTRY
# ------------------------------------------------------------

class EternalBloomSystems:
    def __init__(self):
        self.update_systems = [
            CINEMATICS,
            QUEST_WORLD,
            WEATHER,
            WATER_WORLD,
            ATMOSPHERE,
            DREAM_SKY,
            PARTICLES,
            PETAL_SYSTEM,
            MAGIC_SYSTEM,
            SPARK_SYSTEM,
            FLOATING_FLOWERS,
            FLOWER_FIELD,
            GRASS_FIELD,
            FOREST_DECORATION,
            LIGHT_ATMOSPHERE,
            MAGIC,
            CHARACTERS,
            EXPLORATION,
        ]

        self.draw_systems = [
            DREAM_SKY,
            TERRAIN,
            GRASS_FIELD,
            FOREST_DECORATION,
            FLOWER_FIELD,
            FLOATING_FLOWERS,
            WATER_WORLD,
            WEATHER,
            ATMOSPHERE,
            DREAM_SKY,
            MAGIC,
            PARTICLES,
            PETAL_SYSTEM,
            MAGIC_SYSTEM,
            SPARK_SYSTEM,
            LIGHT_ATMOSPHERE,
            CHARACTERS,
            EXPLORATION,
        ]

    def update(self, dt):
        for system in self.update_systems:
            safe_update(system, dt)

    def draw(self, surface):
        for system in self.draw_systems:
            safe_draw(system, surface)


SYSTEMS = EternalBloomSystems()


# ------------------------------------------------------------
# FINAL BACKGROUND
# ------------------------------------------------------------

class EternalBloomBackground:
    def __init__(self):
        self.surface = pygame.Surface(
            (WIDTH, HEIGHT)
        )

        self.offset = 0
        self.build()

    def build(self):
        top = (13, 10, 35)
        bottom = (45, 25, 75)

        for y in range(HEIGHT):
            ratio = y / max(1, HEIGHT)

            color = (
                int(top[0] + (bottom[0] - top[0]) * ratio),
                int(top[1] + (bottom[1] - top[1]) * ratio),
                int(top[2] + (bottom[2] - top[2]) * ratio)
            )

            pygame.draw.line(
                self.surface,
                color,
                (0, y),
                (WIDTH, y)
            )

    def draw(self, surface):
        surface.blit(
            self.surface,
            (0, 0)
        )


FINAL_BACKGROUND = EternalBloomBackground()


# ------------------------------------------------------------
# FINAL GAME STATE CONTROLLER
# ------------------------------------------------------------

class FinalGameController:
    def __init__(self):
        self.state = "menu"
        self.running = True

        self.elapsed = 0
        self.paused = False

        self.background = FINAL_BACKGROUND
        self.systems = SYSTEMS

        self.font = pygame.font.SysFont(
            "arial",
            22
        )

        self.small_font = pygame.font.SysFont(
            "arial",
            15
        )

        self.menu_started = False

        MAIN_MENU.start_callback = self.start_game
        MAIN_MENU.settings_callback = self.open_settings
        MAIN_MENU.quit_callback = self.quit_game

        PAUSE_MENU.resume_callback = self.resume_game
        PAUSE_MENU.menu_callback = self.return_to_menu

    def start_game(self):
        self.state = "playing"
        self.menu_started = True

        MAIN_MENU.active = False
        PAUSE_MENU.active = False

        QUESTS.start_quest("The First Bloom")

        OBJECTIVE_TRACKER.set_objective(
            "Explore the garden and discover its secrets."
        )

        SCREEN_TRANSITION.fade_in(1.5)

        LETTERBOX.show(0)

        print("Eternal Bloom journey started.")

    def open_settings(self):
        SETTINGS_MENU.toggle()

    def pause_game(self):
        if self.state != "playing":
            return

        self.state = "paused"
        PAUSE_MENU.active = True

    def resume_game(self):
        self.state = "playing"
        PAUSE_MENU.active = False

    def return_to_menu(self):
        self.state = "menu"

        MAIN_MENU.active = True
        PAUSE_MENU.active = False

    def quit_game(self):
        self.running = False

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.quit_game()
            return

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if SETTINGS_MENU.visible:
                    SETTINGS_MENU.visible = False
                elif INVENTORY_UI.visible:
                    INVENTORY_UI.visible = False
                elif QUEST_UI.visible:
                    QUEST_UI.visible = False
                elif self.state == "playing":
                    self.pause_game()
                elif self.state == "paused":
                    self.resume_game()

            if self.state == "playing":
                if event.key == pygame.K_i:
                    toggle_inventory()

                elif event.key == pygame.K_j:
                    toggle_quest_journal()

                elif event.key == pygame.K_o:
                    toggle_settings()

                elif event.key == pygame.K_F3:
                    global SHOW_DEBUG
                    SHOW_DEBUG = not SHOW_DEBUG

        if self.state == "menu":
            safe_event(MAIN_MENU, event)

        elif self.state == "paused":
            safe_event(PAUSE_MENU, event)

        if SETTINGS_MENU.visible:
            safe_event(SETTINGS_MENU, event)

    def update(self, dt):
        self.elapsed += dt

        mouse_position = pygame.mouse.get_pos()

        UI_MANAGER.update(mouse_position)

        if self.state == "playing":
            if not PAUSE_MENU.active:
                self.systems.update(dt)

        if SETTINGS.camera_shake:
            pass
        else:
            CINEMATIC_CAMERA.offset_x = 0
            CINEMATIC_CAMERA.offset_y = 0

    def draw_debug(self, surface):
        if not SHOW_DEBUG:
            return

        fps = FINAL_CLOCK.get_fps()

        text = self.small_font.render(
            f"FPS: {fps:.1f} | Time: {self.elapsed:.1f}",
            True,
            (255, 255, 255)
        )

        surface.blit(text, (12, 12))

    def draw(self, surface):
        self.background.draw(surface)

        if self.state == "playing" or self.state == "paused":

            self.systems.draw(surface)

            GAME_HUD.draw(surface)

            QUEST_WORLD.draw(surface)

            INVENTORY_UI.draw(surface)
            QUEST_UI.draw(surface)

            CINEMATICS.draw(surface)

            if self.state == "paused":
                PAUSE_MENU.draw(surface)

            SETTINGS_MENU.draw(surface)

        elif self.state == "menu":
            MAIN_MENU.draw(surface)

            SETTINGS_MENU.draw(surface)

        self.draw_debug(surface)

    def quit(self):
        self.running = False


# ------------------------------------------------------------
# FINAL STARTUP
# ------------------------------------------------------------
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("ETERNAL BLOOM")
FINAL_GAME = FinalGameController()


# ------------------------------------------------------------
# MAIN GAME LOOP
# ------------------------------------------------------------

def run_eternal_bloom():
    global GAME_RUNNING

    print("")
    print("======================================")
    print("          ETERNAL BLOOM")
    print("       A PROCEDURAL DREAM GARDEN")
    print("======================================")
    print("")
    print("Controls:")
    print("WASD / Arrow Keys - Movement")
    print("I - Inventory")
    print("J - Quest Journal")
    print("O - Settings")
    print("ESC - Pause / Resume")
    print("F3 - Debug Information")
    print("")

    while FINAL_GAME.running:

        dt = FINAL_CLOCK.tick(
            FINAL_FPS
        ) / 1000.0

        dt = min(dt, 0.05)

        # INPUT
        for event in pygame.event.get():
            FINAL_GAME.handle_event(event)

        # UPDATE
        FINAL_GAME.update(dt)

        # RENDER
        FINAL_GAME.draw(screen)

        # DISPLAY
        pygame.display.flip()

    GAME_RUNNING = False

    pygame.quit()


# ------------------------------------------------------------
# START ETERNAL BLOOM
# ------------------------------------------------------------

if __name__ == "__main__":
    run_eternal_bloom()