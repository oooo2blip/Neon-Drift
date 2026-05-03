import pygame
import random
import math
from config import *
from utils import draw_neon_rect, ParticleSystem


class Obstacle:
    def __init__(self, track_index, track_system, speed, obstacle_type=OBSTACLE_TYPE_NORMAL):
        self.track_system = track_system
        self.track_index = track_index
        self.x = track_system.get_track_center(track_index)
        self.y = -OBSTACLE_HEIGHT
        self.width = OBSTACLE_WIDTH
        self.height = OBSTACLE_HEIGHT
        self.speed = speed
        self.obstacle_type = obstacle_type
        self.active = True
        self.particle_system = ParticleSystem()
        
        self.rotation = random.uniform(-5, 5)
        self.wobble_phase = random.uniform(0, 2 * 3.14159)
        self.wobble_speed = random.uniform(1, 3)
        self.wobble_amplitude = random.uniform(0, 5)
        
        self._init_type_specific()

    def _init_type_specific(self):
        if self.obstacle_type == OBSTACLE_TYPE_MOVING:
            self.color = NEON_ORANGE
            self.move_direction = random.choice([-1, 1])
            self.move_phase = 0
            self.base_track_x = self.track_system.get_track_center(self.track_index)
        elif self.obstacle_type == OBSTACLE_TYPE_BLOCKER:
            self.color = NEON_YELLOW
            self.is_blocking = True
        elif self.obstacle_type == OBSTACLE_TYPE_FLASHING:
            self.color = NEON_CYAN
            self.visible = True
            self.flash_timer = 0
        else:
            self.color = OBSTACLE_COLOR

    def update(self, dt, current_speed, game_time):
        self.speed = current_speed
        
        if self.obstacle_type == OBSTACLE_TYPE_BLOCKER:
            if self.is_blocking:
                pass
            else:
                self.y += self.speed * dt * 60
        else:
            self.y += self.speed * dt * 60
        
        if self.y > SCREEN_HEIGHT + self.height:
            self.active = False
        
        self.wobble_phase += self.wobble_speed * dt
        
        if self.obstacle_type == OBSTACLE_TYPE_MOVING:
            self._update_moving(dt)
        elif self.obstacle_type == OBSTACLE_TYPE_FLASHING:
            self._update_flashing(dt)
        else:
            current_track_x = self.track_system.get_track_center(self.track_index)
            target_x = current_track_x + math.sin(self.wobble_phase) * self.wobble_amplitude
            self.x = self.x + (target_x - self.x) * 0.1
        
        self.particle_system.update(dt)
        
        if random.random() < 0.02:
            self._emit_trail_particle()

    def _update_moving(self, dt):
        self.move_phase += MOVING_OBSTACLE_SPEED * dt
        current_track_x = self.track_system.get_track_center(self.track_index)
        offset = math.sin(self.move_phase) * MOVING_OBSTACLE_RANGE
        target_x = current_track_x + offset
        self.x = self.x + (target_x - self.x) * 0.1

    def _update_flashing(self, dt):
        self.flash_timer += dt
        if self.flash_timer >= FLASHING_INTERVAL:
            self.visible = not self.visible
            self.flash_timer = 0
        
        current_track_x = self.track_system.get_track_center(self.track_index)
        target_x = current_track_x + math.sin(self.wobble_phase) * self.wobble_amplitude
        self.x = self.x + (target_x - self.x) * 0.1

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
        
        if self.obstacle_type == OBSTACLE_TYPE_FLASHING and not self.visible:
            return False
        
        player_rect = player.get_rect()
        obstacle_rect = self.get_rect()
        
        collision_margin = -5
        expanded_player_rect = player_rect.inflate(collision_margin, collision_margin)
        
        return expanded_player_rect.colliderect(obstacle_rect)
    
    def is_blocking_track(self, track_index):
        if self.obstacle_type != OBSTACLE_TYPE_BLOCKER:
            return False
        if not self.is_blocking:
            return False
        return self.track_index == track_index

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
        
        if self.obstacle_type == OBSTACLE_TYPE_FLASHING and not self.visible:
            flash_alpha = int(30 * abs(math.sin(self.flash_timer * math.pi / FLASHING_INTERVAL)))
            if flash_alpha > 0:
                obstacle_rect = self.get_rect()
                flash_color = (*self.color[:3], flash_alpha)
                pygame.draw.rect(surface, flash_color, obstacle_rect, 2)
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
        
        if self.obstacle_type == OBSTACLE_TYPE_MOVING:
            arrow_color = (*self.color[:3], 255)
            pygame.draw.polygon(
                surface, arrow_color,
                [
                    (center_x - 10, center_y),
                    (center_x - 5, center_y - 5),
                    (center_x - 5, center_y + 5)
                ]
            )
            pygame.draw.polygon(
                surface, arrow_color,
                [
                    (center_x + 10, center_y),
                    (center_x + 5, center_y - 5),
                    (center_x + 5, center_y + 5)
                ]
            )
        elif self.obstacle_type == OBSTACLE_TYPE_BLOCKER:
            block_color = (*self.color[:3], 255)
            pygame.draw.line(surface, block_color, (center_x - 12, center_y), (center_x + 12, center_y), 4)
            pygame.draw.line(surface, block_color, (center_x, center_y - 8), (center_x, center_y + 8), 4)
        else:
            warning_color = (*NEON_YELLOW[:3], 200)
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
        self.special_obstacle_chance = DIFFICULTY_SPECIAL_OBSTACLE_BASE_CHANCE

    def update(self, dt, current_speed, game_time):
        self.spawn_timer += dt
        
        difficulty_factor = 1 + (game_time // DIFFICULTY_INCREASE_INTERVAL) * 0.2
        current_spawn_interval = max(self.spawn_interval / difficulty_factor, DIFFICULTY_MIN_SPAWN_INTERVAL)
        
        self.special_obstacle_chance = min(
            DIFFICULTY_SPECIAL_OBSTACLE_BASE_CHANCE + game_time * DIFFICULTY_INCREASE_RATE * 0.01,
            DIFFICULTY_SPECIAL_OBSTACLE_MAX_CHANCE
        )
        
        if self.spawn_timer >= current_spawn_interval:
            self._spawn_obstacle(current_speed)
            self.spawn_timer = 0
        
        for obstacle in self.obstacles:
            obstacle.update(dt, current_speed, game_time)
        
        self.obstacles = [obs for obs in self.obstacles if obs.active and not obs.is_off_screen()]

    def _spawn_obstacle(self, speed):
        available_tracks = list(range(NUM_TRACKS))
        
        blocked_tracks = self.get_blocked_tracks()
        available_tracks = [t for t in available_tracks if t not in blocked_tracks]
        
        if not available_tracks:
            available_tracks = list(range(NUM_TRACKS))
        
        if self.last_spawn_track >= 0 and len(available_tracks) > 1:
            available_tracks = [t for t in available_tracks if t != self.last_spawn_track]
        
        if not available_tracks:
            return
        
        track_index = random.choice(available_tracks)
        self.last_spawn_track = track_index
        
        obstacle_type = self._select_obstacle_type()
        obstacle = Obstacle(track_index, self.track_system, speed, obstacle_type)
        self.obstacles.append(obstacle)
    
    def _select_obstacle_type(self):
        if random.random() < self.special_obstacle_chance:
            special_types = [OBSTACLE_TYPE_MOVING, OBSTACLE_TYPE_FLASHING]
            if random.random() < 0.3:
                special_types.append(OBSTACLE_TYPE_BLOCKER)
            return random.choice(special_types)
        return OBSTACLE_TYPE_NORMAL
    
    def get_blocked_tracks(self):
        blocked = set()
        for obstacle in self.obstacles:
            if obstacle.obstacle_type == OBSTACLE_TYPE_BLOCKER and obstacle.is_blocking:
                blocked.add(obstacle.track_index)
        return list(blocked)
    
    def is_track_blocked(self, track_index):
        for obstacle in self.obstacles:
            if obstacle.is_blocking_track(track_index):
                return True
        return False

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
