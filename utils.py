import pygame
import random
import math
from config import *


def draw_neon_line(surface, color, start_pos, end_pos, width=2, glow=True):
    if glow:
        glow_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        for i in range(3):
            glow_width = width + (2 - i) * 2
            alpha = 50 + i * 30
            glow_color = (*color[:3], alpha)
            pygame.draw.line(glow_surface, glow_color, start_pos, end_pos, glow_width)
        surface.blit(glow_surface, (0, 0))
    pygame.draw.line(surface, color, start_pos, end_pos, width)


def draw_neon_rect(surface, color, rect, width=2, glow=True):
    if glow:
        glow_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        for i in range(3):
            glow_width = width + (2 - i) * 2
            alpha = 50 + i * 30
            glow_color = (*color[:3], alpha)
            pygame.draw.rect(glow_surface, glow_color, rect, glow_width)
        surface.blit(glow_surface, (0, 0))
    pygame.draw.rect(surface, color, rect, width)


def draw_neon_circle(surface, color, center, radius, width=2, glow=True):
    if glow:
        glow_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        for i in range(3):
            glow_radius = radius + (2 - i) * 2
            alpha = 50 + i * 30
            glow_color = (*color[:3], alpha)
            pygame.draw.circle(glow_surface, glow_color, center, glow_radius, width)
        surface.blit(glow_surface, (0, 0))
    pygame.draw.circle(surface, color, center, radius, width)


def get_track_center(track_index):
    total_tracks_width = NUM_TRACKS * TRACK_WIDTH + (NUM_TRACKS - 1) * TRACK_SPACING
    start_x = (SCREEN_WIDTH - total_tracks_width) // 2
    track_x = start_x + track_index * (TRACK_WIDTH + TRACK_SPACING) + TRACK_WIDTH // 2
    return track_x


def interpolate(a, b, t):
    return a + (b - a) * t


def ease_out_cubic(t):
    return 1 - pow(1 - t, 3)


def ease_in_out_cubic(t):
    return 4 * t * t * t if t < 0.5 else 1 - pow(-2 * t + 2, 3) / 2


class Particle:
    def __init__(self, x, y, color, velocity=None, lifetime=PARTICLE_LIFETIME):
        self.x = x
        self.y = y
        self.color = color
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.size = PARTICLE_SIZE
        self.alpha = 255
        self.velocity = velocity or Vector2(
            random.uniform(-PARTICLE_SPEED, PARTICLE_SPEED),
            random.uniform(-PARTICLE_SPEED, PARTICLE_SPEED)
        )

    def update(self, dt):
        self.x += self.velocity.x * dt * 60
        self.y += self.velocity.y * dt * 60
        self.lifetime -= dt
        self.alpha = int(255 * (self.lifetime / self.max_lifetime))

    def draw(self, surface):
        if self.lifetime > 0:
            color_with_alpha = (*self.color[:3], self.alpha)
            pygame.draw.circle(surface, color_with_alpha, (int(self.x), int(self.y)), self.size)


class ParticleSystem:
    def __init__(self):
        self.particles = []

    def emit(self, x, y, color, count=PARTICLE_COUNT):
        for _ in range(count):
            self.particles.append(Particle(x, y, color))

    def emit_with_direction(self, x, y, color, direction, count=PARTICLE_COUNT):
        for _ in range(count):
            angle = direction.angle_to(Vector2(1, 0)) + random.uniform(-30, 30)
            speed = random.uniform(PARTICLE_SPEED * 0.5, PARTICLE_SPEED * 1.5)
            velocity = Vector2(math.cos(math.radians(angle)) * speed, 
                              math.sin(math.radians(angle)) * speed)
            self.particles.append(Particle(x, y, color, velocity))

    def update(self, dt):
        self.particles = [p for p in self.particles if p.lifetime > 0]
        for particle in self.particles:
            particle.update(dt)

    def draw(self, surface):
        for particle in self.particles:
            particle.draw(surface)


class GlowEffect:
    def __init__(self):
        pass

    @staticmethod
    def create_glow_surface(size, color, alpha=GLOW_EFFECT_ALPHA):
        surface = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.rect(surface, (*color[:3], alpha), surface.get_rect())
        return surface

    @staticmethod
    def draw_glowing_text(surface, text, font, color, pos, glow_color=None, glow_radius=GLOW_EFFECT_RADIUS):
        if glow_color is None:
            glow_color = color
        
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect(center=pos)
        
        for offset_x in range(-glow_radius, glow_radius + 1):
            for offset_y in range(-glow_radius, glow_radius + 1):
                if offset_x != 0 or offset_y != 0:
                    alpha = int(255 * (1 - math.sqrt(offset_x**2 + offset_y**2) / glow_radius) / 2)
                    if alpha > 0:
                        glow_surface = font.render(text, True, (*glow_color[:3], alpha))
                        surface.blit(glow_surface, (text_rect.x + offset_x, text_rect.y + offset_y))
        
        surface.blit(text_surface, text_rect)
