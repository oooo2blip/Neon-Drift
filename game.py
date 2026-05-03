import pygame
import sys
import time
import math
from config import *
from track import TrackSystem
from player import Player
from obstacle import ObstacleManager
from utils import ParticleSystem, GlowEffect, draw_neon_rect


class Game:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Neon Drift: 光轨逃逸")
        
        self.clock = pygame.time.Clock()
        self.running = True
        self.game_state = "menu"
        
        self.track_system = TrackSystem()
        self.player = Player(self.track_system)
        self.obstacle_manager = ObstacleManager(self.track_system)
        self.particle_system = ParticleSystem()
        
        self.score = 0
        self.high_score = 0
        self.game_time = 0
        self.current_speed = INITIAL_SPEED
        self.speed_increase_timer = 0
        self.long_survival_timer = 0
        self.perfect_dodge_count = 0
        self.last_perfect_dodge_time = 0
        
        self._load_fonts()
        self._load_sounds()
        
        self.menu_selection = 0
        self.menu_items = ["开始游戏", "游戏说明", "退出游戏"]

    def _load_fonts(self):
        try:
            self.font_large = pygame.font.SysFont("Arial", FONT_SIZE_LARGE, bold=True)
            self.font_medium = pygame.font.SysFont("Arial", FONT_SIZE_MEDIUM, bold=True)
            self.font_small = pygame.font.SysFont("Arial", FONT_SIZE_SMALL)
        except:
            self.font_large = pygame.font.Font(None, FONT_SIZE_LARGE)
            self.font_medium = pygame.font.Font(None, FONT_SIZE_MEDIUM)
            self.font_small = pygame.font.Font(None, FONT_SIZE_SMALL)

    def _load_sounds(self):
        try:
            pygame.mixer.music.load("background.mp3")
            pygame.mixer.music.set_volume(0.3)
        except:
            pass

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            if event.type == pygame.KEYDOWN:
                if self.game_state == "menu":
                    self._handle_menu_input(event)
                elif self.game_state == "playing":
                    self._handle_game_input(event)
                elif self.game_state == "paused":
                    if event.key == pygame.K_p or event.key == pygame.K_ESCAPE:
                        self.game_state = "playing"
                elif self.game_state == "game_over":
                    self._handle_gameover_input(event)

    def _handle_menu_input(self, event):
        if event.key == pygame.K_UP:
            self.menu_selection = (self.menu_selection - 1) % len(self.menu_items)
        elif event.key == pygame.K_DOWN:
            self.menu_selection = (self.menu_selection + 1) % len(self.menu_items)
        elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
            self._execute_menu_selection()

    def _execute_menu_selection(self):
        if self.menu_selection == 0:
            self._start_game()
        elif self.menu_selection == 1:
            self.game_state = "instructions"
        elif self.menu_selection == 2:
            self.running = False

    def _handle_game_input(self, event):
        if event.key == pygame.K_LEFT or event.key == pygame.K_a:
            self.player.move_left()
        elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
            self.player.move_right()
        elif event.key == pygame.K_p or event.key == pygame.K_ESCAPE:
            self.game_state = "paused"

    def _handle_gameover_input(self, event):
        if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
            self._start_game()
        elif event.key == pygame.K_ESCAPE:
            self.game_state = "menu"

    def _start_game(self):
        self.game_state = "playing"
        self.score = 0
        self.game_time = 0
        self.current_speed = INITIAL_SPEED
        self.speed_increase_timer = 0
        self.long_survival_timer = 0
        self.perfect_dodge_count = 0
        self.last_perfect_dodge_time = 0
        
        self.track_system = TrackSystem()
        self.player = Player(self.track_system)
        self.obstacle_manager = ObstacleManager(self.track_system)
        self.particle_system = ParticleSystem()

    def update(self, dt):
        if self.game_state == "playing":
            self._update_game(dt)

    def _update_game(self, dt):
        self.game_time += dt
        
        self.speed_increase_timer += dt
        if self.speed_increase_timer >= SPEED_INCREASE_INTERVAL:
            self.current_speed = min(self.current_speed + SPEED_INCREASE_AMOUNT, MAX_SPEED)
            self.speed_increase_timer = 0
        
        self.long_survival_timer += dt
        if self.long_survival_timer >= LONG_SURVIVAL_BONUS_INTERVAL:
            self.score += LONG_SURVIVAL_BONUS
            self.long_survival_timer = 0
            self.particle_system.emit(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2, NEON_GREEN, 30)
        
        self.track_system.update(self.game_time, self.current_speed, dt)
        self.player.update(dt, self.game_time)
        self.obstacle_manager.update(dt, self.current_speed, self.game_time)
        self.particle_system.update(dt)
        
        perfect_dodges = self.obstacle_manager.check_perfect_dodges(self.player)
        if perfect_dodges > 0:
            self.perfect_dodge_count += perfect_dodges
            self.score += PERFECT_DODGE_BONUS * perfect_dodges
            self.last_perfect_dodge_time = self.game_time
        
        collision = self.obstacle_manager.check_collisions(self.player)
        if collision:
            self._game_over()
        
        self.score += int(self.current_speed * dt * 10)

    def _game_over(self):
        self.game_state = "game_over"
        if self.score > self.high_score:
            self.high_score = self.score
        
        self.particle_system.emit(self.player.x, self.player.y, NEON_RED, 50)

    def draw(self):
        self.screen.fill(BLACK)
        
        if self.game_state == "menu":
            self._draw_menu()
        elif self.game_state == "playing":
            self._draw_game()
        elif self.game_state == "paused":
            self._draw_game()
            self._draw_pause_overlay()
        elif self.game_state == "game_over":
            self._draw_game()
            self._draw_gameover_overlay()
        elif self.game_state == "instructions":
            self._draw_instructions()
        
        pygame.display.flip()

    def _draw_menu(self):
        self.track_system.draw(self.screen)
        
        title_text = "NEON DRIFT"
        subtitle_text = "光轨逃逸"
        
        title_surface = self.font_large.render(title_text, True, NEON_PINK)
        subtitle_surface = self.font_medium.render(subtitle_text, True, NEON_BLUE)
        
        title_rect = title_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4))
        subtitle_rect = subtitle_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4 + 60))
        
        GlowEffect.draw_glowing_text(self.screen, title_text, self.font_large, NEON_PINK, title_rect.center)
        GlowEffect.draw_glowing_text(self.screen, subtitle_text, self.font_medium, NEON_BLUE, subtitle_rect.center)
        
        for i, item in enumerate(self.menu_items):
            y_pos = SCREEN_HEIGHT // 2 + i * 60
            is_selected = i == self.menu_selection
            
            color = NEON_GREEN if is_selected else (*WHITE[:3], 180)
            
            if is_selected:
                indicator = "> "
                text = indicator + item + " <"
            else:
                text = item
            
            text_surface = self.font_medium.render(text, True, color)
            text_rect = text_surface.get_rect(center=(SCREEN_WIDTH // 2, y_pos))
            
            if is_selected:
                GlowEffect.draw_glowing_text(self.screen, text, self.font_medium, NEON_GREEN, text_rect.center, glow_color=NEON_GREEN)
            else:
                self.screen.blit(text_surface, text_rect)
        
        high_score_text = f"最高分: {self.high_score}"
        high_score_surface = self.font_small.render(high_score_text, True, NEON_ORANGE)
        high_score_rect = high_score_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
        self.screen.blit(high_score_surface, high_score_rect)

    def _draw_game(self):
        self.track_system.draw(self.screen)
        self.obstacle_manager.draw(self.screen)
        self.player.draw(self.screen)
        self.particle_system.draw(self.screen)
        
        self._draw_hud()

    def _draw_hud(self):
        score_text = f"分数: {self.score}"
        score_surface = self.font_medium.render(score_text, True, SCORE_COLOR)
        self.screen.blit(score_surface, (20, 20))
        
        speed_text = f"速度: {self.current_speed:.1f}x"
        speed_color = NEON_ORANGE if self.current_speed > 8 else NEON_BLUE
        speed_surface = self.font_small.render(speed_text, True, speed_color)
        self.screen.blit(speed_surface, (20, 70))
        
        time_text = f"时间: {int(self.game_time)}秒"
        time_surface = self.font_small.render(time_text, True, WHITE)
        self.screen.blit(time_surface, (20, 100))
        
        perfect_text = f"完美闪避: {self.perfect_dodge_count}"
        perfect_surface = self.font_small.render(perfect_text, True, NEON_GREEN)
        perfect_rect = perfect_surface.get_rect(topright=(SCREEN_WIDTH - 20, 20))
        self.screen.blit(perfect_surface, perfect_rect)
        
        if self.game_time >= TRACK_WARP_START_TIME:
            warning_text = "轨道扭曲中!"
            warning_surface = self.font_small.render(warning_text, True, NEON_RED)
            warning_rect = warning_surface.get_rect(topright=(SCREEN_WIDTH - 20, 60))
            self.screen.blit(warning_surface, warning_rect)

    def _draw_pause_overlay(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((*BLACK[:3], 150))
        self.screen.blit(overlay, (0, 0))
        
        pause_text = "游戏暂停"
        GlowEffect.draw_glowing_text(
            self.screen, pause_text, self.font_large, NEON_PINK,
            (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50)
        )
        
        resume_text = "按 P 或 ESC 继续"
        resume_surface = self.font_small.render(resume_text, True, WHITE)
        resume_rect = resume_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 30))
        self.screen.blit(resume_surface, resume_rect)

    def _draw_gameover_overlay(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((*BLACK[:3], 180))
        self.screen.blit(overlay, (0, 0))
        
        title_text = "游戏结束"
        GlowEffect.draw_glowing_text(
            self.screen, title_text, self.font_large, NEON_RED,
            (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4)
        )
        
        score_text = f"最终分数: {self.score}"
        GlowEffect.draw_glowing_text(
            self.screen, score_text, self.font_medium, SCORE_COLOR,
            (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 30)
        )
        
        if self.score >= self.high_score:
            new_record_text = "新纪录!"
            GlowEffect.draw_glowing_text(
                self.screen, new_record_text, self.font_medium, NEON_GREEN,
                (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20)
            )
        
        high_score_text = f"最高分: {self.high_score}"
        high_score_surface = self.font_small.render(high_score_text, True, NEON_ORANGE)
        high_score_rect = high_score_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 70))
        self.screen.blit(high_score_surface, high_score_rect)
        
        perfect_text = f"完美闪避: {self.perfect_dodge_count}次"
        perfect_surface = self.font_small.render(perfect_text, True, NEON_GREEN)
        perfect_rect = perfect_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100))
        self.screen.blit(perfect_surface, perfect_rect)
        
        time_text = f"存活时间: {int(self.game_time)}秒"
        time_surface = self.font_small.render(time_text, True, WHITE)
        time_rect = time_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 130))
        self.screen.blit(time_surface, time_rect)
        
        restart_text = "按 ENTER 重新开始 | ESC 返回菜单"
        restart_surface = self.font_small.render(restart_text, True, (*WHITE[:3], 180))
        restart_rect = restart_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
        self.screen.blit(restart_surface, restart_rect)

    def _draw_instructions(self):
        self.track_system.draw(self.screen)
        
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((*BLACK[:3], 100))
        self.screen.blit(overlay, (0, 0))
        
        title_text = "游戏说明"
        GlowEffect.draw_glowing_text(
            self.screen, title_text, self.font_large, NEON_BLUE,
            (SCREEN_WIDTH // 2, 80)
        )
        
        instructions = [
            "控制方式:",
            "  ← / A - 向左切换轨道",
            "  → / D - 向右切换轨道",
            "  P / ESC - 暂停游戏",
            "",
            "游戏机制:",
            f"  切换轨道有 {DRIFT_DELAY_MIN}-{DRIFT_DELAY_MAX} 秒延迟",
            f"  {TRACK_WARP_START_TIME}秒后轨道开始扭曲",
            "  游戏时间越长，速度越快",
            "",
            "得分规则:",
            f"  存活时间越长分数越高",
            f"  完美闪避 +{PERFECT_DODGE_BONUS}分",
            f"  每存活{LONG_SURVIVAL_BONUS_INTERVAL}秒 +{LONG_SURVIVAL_BONUS}分"
        ]
        
        y_start = 160
        for i, line in enumerate(instructions):
            if line == "":
                continue
            
            color = NEON_GREEN if ":" in line else WHITE
            surface = self.font_small.render(line, True, color)
            rect = surface.get_rect(topleft=(100, y_start + i * 35))
            self.screen.blit(surface, rect)
        
        back_text = "按 ESC 返回菜单"
        back_surface = self.font_small.render(back_text, True, NEON_ORANGE)
        back_rect = back_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
        self.screen.blit(back_surface, back_rect)

    def run(self):
        last_time = time.time()
        
        while self.running:
            current_time = time.time()
            dt = current_time - last_time
            last_time = current_time
            
            dt = min(dt, 0.1)
            
            self.handle_events()
            self.update(dt)
            self.draw()
            
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()
