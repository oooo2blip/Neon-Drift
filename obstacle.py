import pygame
import random
import math
from config import *
from utils import draw_neon_rect, ParticleSystem


class Obstacle:
    def __init__(self, track_index, track_system, speed):
        self.track_system = track_system
        self.track_index = track_index
        self.x = track_system.get_track_center(track_index)
        self.y = -OBSTACLE_HEIGHT
        self.width = OBSTACLE_WIDTH
        self.height = OBSTACLE_HEIGHT
        self.speed = speed
        self.color = OBSTACLE_COLOR
        self.active = True
        self.particle_system = ParticleSystem()
        
        self.rotation = random.uniform(-5, 5)
        self.wobble_phase = random.uniform(0, 2 * 3.14159)
        self.wobble_speed = random.uniform(1, 3)
        self.wobble_amplitude = random.uniform(0, 5)

    def update(self, dt, current_speed, game_time):
        self.speed = current_speed
        self.y += self.speed * dt * 60
        
        if self.y > SCREEN_HEIGHT + self.height:
            self.active = False
        
        self.wobble_phase += self.wobble_speed * dt
        current_track_x = self.track_system.get_track_center(self.track_index)
        target_x = current_track_x + math.sin(self.wobble_phase) * self.wobble_amplitude
        
        self.x = self.x + (target_x - self.x) * 0.1
        
        self.particle_system.update(dt)
        
        if random.random() < 0.02:
            self._emit_trail_particle()

    def _emit_trail_particle(self):
        trail_color = (*self.color[:3], 150)
        self.particle_system.emit_with_direction(
            self.x, self.y + self.height // 2,
            trail_color,
            pygame.Vector2(0, 1)
        )

    def get_rect(self):
        return pygame.Rect(
            self.x - self.width // 2,
            self.y - self.height // 2,
            self.width,
            self.height
        )

    def check_collision(self, player):
        if player.is_invincible:
            return False
        
        player_rect = player.get_rect()
        obstacle_rect = self.get_rect()
        
        collision_margin = -5
        expanded_player_rect = player_rect.inflate(collision_margin, collision_margin)
        
        return expanded_player_rect.colliderect(obstacle_rect)

    def check_perfect_dodge(self, player):
        player_rect = player.get_rect()
        obstacle_rect = self.get_rect()
        
        dx = abs(player_rect.centerx - obstacle_rect.centerx)
        dy = abs(player_rect.centery - obstacle_rect.centery)
        
        if dx < PERFECT_DODGE_DISTANCE and dy < PERFECT_DODGE_DISTANCE:
            if not self.check_collision(player):
                return True
        return False

    def draw(self, surface):
        self.particle_system.draw(surface)
        
        if not self.active:
            return
        
        obstacle_rect = self.get_rect()
        
        glow_color = (*self.color[:3], 80)
        glow_rect = obstacle_rect.inflate(15, 15)
        pygame.draw.rect(surface, glow_color, glow_rect, border_radius=3)
        
        draw_neon_rect(
            surface, self.color, obstacle_rect,
            width=3, glow=True
        )
        
        inner_color = (*self.color[:3], 200)
        inner_rect = obstacle_rect.inflate(-10, -10)
        pygame.draw.rect(surface, inner_color, inner_rect, border_radius=2)
        
        center_x = obstacle_rect.centerx
        center_y = obstacle_rect.centery
        
        warning_color = (*NEON_YELLOW[:3], 200) if 'NEON_YELLOW' in dir() else (*NEON_ORANGE[:3], 200)
        pygame.draw.polygon(
            surface, warning_color,
            [
                (center_x, center_y - 8),
                (center_x - 6, center_y + 6),
                (center_x + 6, center_y + 6)
            ]
        )

    def is_off_screen(self):
        return self.y > SCREEN_HEIGHT + self.height

    def deactivate(self):
        self.active = False


class ObstacleManager:
    def __init__(self, track_system):
        self.track_system = track_system
        self.obstacles = []
        self.spawn_timer = 0
        self.spawn_interval = OBSTACLE_SPAWN_INTERVAL
        self.last_spawn_track = -1

    def update(self, dt, current_speed, game_time):
        self.spawn_timer += dt
        
        difficulty_factor = 1 + (game_time // DIFFICULTY_INCREASE_INTERVAL) * 0.2
        current_spawn_interval = max(self.spawn_interval / difficulty_factor, 0.5)
        
        if self.spawn_timer >= current_spawn_interval:
            self._spawn_obstacle(current_speed)
            self.spawn_timer = 0
        
        for obstacle in self.obstacles:
            obstacle.update(dt, current_speed, game_time)
        
        self.obstacles = [obs for obs in self.obstacles if obs.active and not obs.is_off_screen()]

    def _spawn_obstacle(self, speed):
        available_tracks = list(range(NUM_TRACKS))
        
        if self.last_spawn_track >= 0 and len(available_tracks) > 1:
            available_tracks = [t for t in available_tracks if t != self.last_spawn_track]
        
        track_index = random.choice(available_tracks)
        self.last_spawn_track = track_index
        
        obstacle = Obstacle(track_index, self.track_system, speed)
        self.obstacles.append(obstacle)

    def check_collisions(self, player):
        for obstacle in self.obstacles:
            if obstacle.check_collision(player):
                return obstacle
        return None

    def check_perfect_dodges(self, player):
        perfect_dodges = 0
        for obstacle in self.obstacles:
            if obstacle.check_perfect_dodge(player):
                if player.check_perfect_dodge(obstacle):
                    perfect_dodges += 1
        return perfect_dodges

    def draw(self, surface):
        for obstacle in self.obstacles:
            obstacle.draw(surface)

    def get_obstacle_count(self):
        return len(self.obstacles)

    def reset(self):
        self.obstacles = []
        self.spawn_timer = 0
        self.last_spawn_track = -1
