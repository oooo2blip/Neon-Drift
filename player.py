import pygame
import random
from config import *
from utils import draw_neon_rect, interpolate, ease_in_out_cubic, ParticleSystem, GlowEffect


class Player:
    def __init__(self, track_system):
        self.track_system = track_system
        self.current_track = NUM_TRACKS // 2
        self.target_track = self.current_track
        self.x = self.track_system.get_track_center(self.current_track)
        self.y = TRACK_Y
        self.width = PLAYER_SIZE
        self.height = PLAYER_SIZE * 1.5
        
        self.is_drifting = False
        self.drift_timer = 0
        self.drift_delay = random.uniform(DRIFT_DELAY_MIN, DRIFT_DELAY_MAX)
        self.drift_progress = 0
        self.start_x = self.x
        self.end_x = self.x
        
        self.perfect_dodge_count = 0
        self.perfect_dodge_cooldown = 0
        self.is_invincible = False
        self.invincible_timer = 0
        
        self.energy = MAX_ENERGY
        self.skill_invincible_cooldown = 0
        self.skill_instant_switch_cooldown = 0
        self.instant_switch_pending = False
        
        self.particle_system = ParticleSystem()
        self.color = PLAYER_COLOR
        self.glow_intensity = 1.0

    def move_left(self):
        if self.instant_switch_pending:
            if self.target_track > 0:
                self._instant_switch(self.target_track - 1)
        elif not self.is_drifting and self.target_track > 0:
            self._start_drift(self.target_track - 1)

    def move_right(self):
        if self.instant_switch_pending:
            if self.target_track < NUM_TRACKS - 1:
                self._instant_switch(self.target_track + 1)
        elif not self.is_drifting and self.target_track < NUM_TRACKS - 1:
            self._start_drift(self.target_track + 1)
    
    def use_invincible_skill(self):
        if self.energy >= SKILL_INVINCIBLE_COST and self.skill_invincible_cooldown <= 0:
            self.energy -= SKILL_INVINCIBLE_COST
            self.skill_invincible_cooldown = SKILL_INVINCIBLE_COOLDOWN
            self.activate_invincibility(SKILL_INVINCIBLE_DURATION)
            self.particle_system.emit(self.x, self.y, NEON_CYAN, 30)
            return True
        return False
    
    def use_instant_switch_skill(self):
        if self.energy >= SKILL_INSTANT_SWITCH_COST and self.skill_instant_switch_cooldown <= 0:
            self.energy -= SKILL_INSTANT_SWITCH_COST
            self.skill_instant_switch_cooldown = SKILL_INSTANT_SWITCH_COOLDOWN
            self.instant_switch_pending = True
            self.particle_system.emit(self.x, self.y, NEON_GREEN, 20)
            return True
        return False
    
    def _instant_switch(self, target_track):
        self.target_track = target_track
        self.current_track = target_track
        self.x = self.track_system.get_track_center(target_track)
        self.instant_switch_pending = False
        self.particle_system.emit_with_direction(
            self.x, self.y, NEON_GREEN,
            pygame.Vector2(0, 0)
        )

    def _start_drift(self, target_track):
        self.is_drifting = True
        self.target_track = target_track
        self.drift_timer = 0
        self.drift_delay = random.uniform(DRIFT_DELAY_MIN, DRIFT_DELAY_MAX)
        self.drift_progress = 0
        self.start_x = self.x
        self.end_x = self.track_system.get_track_center(target_track)
        
        self.particle_system.emit_with_direction(
            self.x, self.y, self.color,
            pygame.Vector2(-1 if target_track < self.current_track else 1, 0)
        )

    def update(self, dt, game_time):
        if self.is_drifting:
            self.drift_timer += dt
            
            if self.drift_timer >= self.drift_delay:
                self.drift_progress = (self.drift_timer - self.drift_delay) / DRIFT_SPEED
                self.drift_progress = min(self.drift_progress, 1.0)
                
                eased_progress = ease_in_out_cubic(self.drift_progress)
                self.x = interpolate(self.start_x, self.end_x, eased_progress)
                
                if self.drift_progress >= 1.0:
                    self._finish_drift()
        else:
            current_track_center = self.track_system.get_track_center(self.current_track)
            if abs(self.x - current_track_center) > 1:
                self.x = interpolate(self.x, current_track_center, 0.1)
        
        if self.perfect_dodge_cooldown > 0:
            self.perfect_dodge_cooldown -= dt
        
        if self.is_invincible:
            self.invincible_timer -= dt
            self.glow_intensity = 0.5 + 0.5 * abs(pygame.time.get_ticks() % 1000 - 500) / 500
            if self.invincible_timer <= 0:
                self.is_invincible = False
                self.glow_intensity = 1.0
        
        if self.energy < MAX_ENERGY:
            self.energy = min(self.energy + ENERGY_REGEN_RATE * dt, MAX_ENERGY)
        
        if self.skill_invincible_cooldown > 0:
            self.skill_invincible_cooldown -= dt
        
        if self.skill_instant_switch_cooldown > 0:
            self.skill_instant_switch_cooldown -= dt
        
        self.particle_system.update(dt)

    def _finish_drift(self):
        self.is_drifting = False
        self.current_track = self.target_track
        self.x = self.track_system.get_track_center(self.current_track)
        self.drift_timer = 0
        self.drift_progress = 0

    def get_rect(self):
        return pygame.Rect(
            self.x - self.width // 2,
            self.y - self.height // 2,
            self.width,
            self.height
        )

    def check_perfect_dodge(self, obstacle):
        if self.perfect_dodge_cooldown > 0:
            return False
        
        player_rect = self.get_rect()
        obstacle_rect = obstacle.get_rect()
        
        dx = abs(player_rect.centerx - obstacle_rect.centerx)
        dy = abs(player_rect.centery - obstacle_rect.centery)
        
        if dx < PERFECT_DODGE_DISTANCE and dy < PERFECT_DODGE_DISTANCE:
            if not player_rect.colliderect(obstacle_rect):
                self.perfect_dodge_count += 1
                self.perfect_dodge_cooldown = 0.5
                self.particle_system.emit(self.x, self.y, NEON_GREEN, 20)
                return True
        
        return False

    def activate_invincibility(self, duration=2.0):
        self.is_invincible = True
        self.invincible_timer = duration

    def draw(self, surface):
        self.particle_system.draw(surface)
        
        player_rect = self.get_rect()
        
        glow_color = (*self.color[:3], int(100 * self.glow_intensity))
        glow_rect = player_rect.inflate(10, 10)
        pygame.draw.rect(surface, glow_color, glow_rect, border_radius=5)
        
        draw_neon_rect(
            surface, self.color, player_rect,
            width=3, glow=True
        )
        
        center_x = player_rect.centerx
        center_y = player_rect.centery
        
        inner_color = (*self.color[:3], 200)
        pygame.draw.circle(surface, inner_color, (center_x, center_y), 8)
        
        direction = 1 if self.is_drifting and self.target_track > self.current_track else \
                   (-1 if self.is_drifting else 0)
        if direction != 0:
            trail_color = (*self.color[:3], 150)
            trail_x = center_x - direction * 20
            pygame.draw.line(
                surface, trail_color,
                (center_x, center_y), (trail_x, center_y), 4
            )
        
        if self.is_drifting:
            self._draw_drift_effect(surface)

    def _draw_drift_effect(self, surface):
        progress = self.drift_progress
        alpha = int(100 * (1 - progress))
        color = (*NEON_PINK[:3], alpha)
        
        trail_rect = pygame.Rect(
            self.start_x - self.width // 2,
            self.y - self.height // 2,
            self.width,
            self.height
        )
        
        pygame.draw.rect(surface, color, trail_rect, 2, border_radius=5)

    def get_perfect_dodge_count(self):
        return self.perfect_dodge_count
    
    def get_energy(self):
        return self.energy
    
    def get_energy_percent(self):
        return self.energy / MAX_ENERGY
    
    def is_invincible_skill_ready(self):
        return self.energy >= SKILL_INVINCIBLE_COST and self.skill_invincible_cooldown <= 0
    
    def is_instant_switch_skill_ready(self):
        return self.energy >= SKILL_INSTANT_SWITCH_COST and self.skill_instant_switch_cooldown <= 0
    
    def get_invincible_cooldown_remaining(self):
        return max(0, self.skill_invincible_cooldown)
    
    def get_instant_switch_cooldown_remaining(self):
        return max(0, self.skill_instant_switch_cooldown)

    def reset(self):
        self.current_track = NUM_TRACKS // 2
        self.target_track = self.current_track
        self.x = self.track_system.get_track_center(self.current_track)
        self.is_drifting = False
        self.drift_timer = 0
        self.drift_progress = 0
        self.perfect_dodge_count = 0
        self.perfect_dodge_cooldown = 0
        self.is_invincible = False
        self.invincible_timer = 0
        
        self.energy = MAX_ENERGY
        self.skill_invincible_cooldown = 0
        self.skill_instant_switch_cooldown = 0
        self.instant_switch_pending = False
        
        self.particle_system = ParticleSystem()
