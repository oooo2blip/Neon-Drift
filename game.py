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
        
        self.combo = 0
        self.max_combo = 0
        self.combo_timer = 0
        self.combo_flash_timer = 0
        self.score_multiplier = COMBO_BASE_MULTIPLIER
        
        self.difficulty_factor = 1.0
        
        self._load_fonts()
        self._load_sounds()
        
        self.menu_selection = 0
        self.menu_items = ["开始游戏", "游戏说明", "退出游戏"]

    def _load_fonts(self):
        chinese_fonts = [
            "Microsoft YaHei",
            "SimHei",
            "SimSun",
            "KaiTi",
            "FangSong",
            "NSimSun",
            "MingLiU",
            "PMingLiU"
        ]
        
        font_loaded = False
        for font_name in chinese_fonts:
            try:
                test_font = pygame.font.SysFont(font_name, 24)
                if test_font:
                    self.font_large = pygame.font.SysFont(font_name, FONT_SIZE_LARGE, bold=True)
                    self.font_medium = pygame.font.SysFont(font_name, FONT_SIZE_MEDIUM, bold=True)
                    self.font_small = pygame.font.SysFont(font_name, FONT_SIZE_SMALL)
                    font_loaded = True
                    break
            except:
                continue
        
        if not font_loaded:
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
        elif event.key == pygame.K_q:
            self.player.use_invincible_skill()
        elif event.key == pygame.K_e:
            self.player.use_instant_switch_skill()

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
        
        self.combo = 0
        self.max_combo = 0
        self.combo_timer = 0
        self.combo_flash_timer = 0
        self.score_multiplier = COMBO_BASE_MULTIPLIER
        
        self.difficulty_factor = 1.0
        
        self.track_system = TrackSystem()
        self.player = Player(self.track_system)
        self.obstacle_manager = ObstacleManager(self.track_system)
        self.particle_system = ParticleSystem()

    def update(self, dt):
        if self.game_state == "playing":
            self._update_game(dt)

    def _update_game(self, dt):
        self.game_time += dt
        
        self.difficulty_factor = 1.0 + self.game_time * DIFFICULTY_INCREASE_RATE
        
        self.speed_increase_timer += dt
        if self.speed_increase_timer >= SPEED_INCREASE_INTERVAL:
            speed_increase = SPEED_INCREASE_AMOUNT * (1 + self.game_time * 0.01)
            self.current_speed = min(self.current_speed + speed_increase, MAX_SPEED)
            self.speed_increase_timer = 0
        
        self.long_survival_timer += dt
        if self.long_survival_timer >= LONG_SURVIVAL_BONUS_INTERVAL:
            self.score += int(LONG_SURVIVAL_BONUS * self.score_multiplier)
            self.long_survival_timer = 0
            self.particle_system.emit(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2, NEON_GREEN, 30)
        
        self.track_system.update(self.game_time, self.current_speed, dt)
        self.player.update(dt, self.game_time)
        self.obstacle_manager.update(dt, self.current_speed, self.game_time)
        self.particle_system.update(dt)
        
        perfect_dodges = self.obstacle_manager.check_perfect_dodges(self.player)
        if perfect_dodges > 0:
            self.perfect_dodge_count += perfect_dodges
            self._increase_combo(perfect_dodges)
            self.score += int(PERFECT_DODGE_BONUS * perfect_dodges * self.score_multiplier)
            self.last_perfect_dodge_time = self.game_time
        
        if self.combo > 0:
            self.combo_timer -= dt
            if self.combo_timer <= 0:
                self._reset_combo()
        
        if self.combo_flash_timer > 0:
            self.combo_flash_timer -= dt
        
        collision = self.obstacle_manager.check_collisions(self.player)
        if collision:
            self._reset_combo()
            self._game_over()
        
        self.score += int(self.current_speed * dt * 10 * self.score_multiplier)
    
    def _increase_combo(self, amount=1):
        self.combo += amount
        self.combo_timer = COMBO_TIMEOUT
        self.combo_flash_timer = COMBO_FLASH_DURATION
        
        if self.combo > self.max_combo:
            self.max_combo = self.combo
        
        multiplier_increase = (self.combo - 1) * COMBO_INCREMENT
        self.score_multiplier = min(COMBO_BASE_MULTIPLIER + multiplier_increase, MAX_COMBO_MULTIPLIER)
    
    def _reset_combo(self):
        self.combo = 0
        self.combo_timer = 0
        self.score_multiplier = COMBO_BASE_MULTIPLIER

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
        
        self._draw_energy_bar()
        
        self._draw_skill_status()
        
        perfect_text = f"完美闪避: {self.perfect_dodge_count}"
        perfect_surface = self.font_small.render(perfect_text, True, NEON_GREEN)
        perfect_rect = perfect_surface.get_rect(topright=(SCREEN_WIDTH - 20, 20))
        self.screen.blit(perfect_surface, perfect_rect)
        
        if self.combo > 0:
            self._draw_combo_display()
        
        if self.game_time >= TRACK_WARP_START_TIME:
            warning_text = "轨道扭曲中!"
            warning_surface = self.font_small.render(warning_text, True, NEON_RED)
            warning_rect = warning_surface.get_rect(topright=(SCREEN_WIDTH - 20, 60))
            self.screen.blit(warning_surface, warning_rect)
    
    def _draw_energy_bar(self):
        energy_percent = self.player.get_energy_percent()
        bar_x = ENERGY_BAR_X
        bar_y = ENERGY_BAR_Y
        bar_width = ENERGY_BAR_WIDTH
        bar_height = ENERGY_BAR_HEIGHT
        
        bg_rect = pygame.Rect(bar_x, bar_y, bar_width, bar_height)
        pygame.draw.rect(self.screen, (*DARK_GRAY[:3], 200), bg_rect)
        pygame.draw.rect(self.screen, (*WHITE[:3], 100), bg_rect, 2)
        
        fill_width = int(bar_width * energy_percent)
        if fill_width > 0:
            fill_rect = pygame.Rect(bar_x + 2, bar_y + 2, fill_width - 4, bar_height - 4)
            
            energy_color = NEON_CYAN
            if energy_percent < 0.3:
                energy_color = NEON_RED
            elif energy_percent < 0.6:
                energy_color = NEON_YELLOW
            
            pygame.draw.rect(self.screen, energy_color, fill_rect)
            
            glow_color = (*energy_color[:3], 80)
            glow_rect = fill_rect.inflate(4, 4)
            pygame.draw.rect(self.screen, glow_color, glow_rect, 2)
        
        energy_text = f"能量: {int(self.player.get_energy())}/{MAX_ENERGY}"
        energy_surface = self.font_small.render(energy_text, True, WHITE)
        self.screen.blit(energy_surface, (bar_x, bar_y - 25))
    
    def _draw_skill_status(self):
        bar_x = ENERGY_BAR_X
        base_y = ENERGY_BAR_Y + ENERGY_BAR_HEIGHT + 30
        
        invincible_ready = self.player.is_invincible_skill_ready()
        instant_switch_ready = self.player.is_instant_switch_skill_ready()
        
        invincible_cd = self.player.get_invincible_cooldown_remaining()
        instant_cd = self.player.get_instant_switch_cooldown_remaining()
        
        invincible_color = NEON_CYAN if invincible_ready else (*NEON_CYAN[:3], 100)
        instant_color = NEON_GREEN if instant_switch_ready else (*NEON_GREEN[:3], 100)
        
        invincible_text = f"[Q] 无敌"
        if invincible_cd > 0:
            invincible_text += f" ({invincible_cd:.1f}s)"
        else:
            invincible_text += " (就绪)"
        
        instant_text = f"[E] 瞬换"
        if instant_cd > 0:
            instant_text += f" ({instant_cd:.1f}s)"
        else:
            instant_text += " (就绪)"
        
        if self.player.instant_switch_pending:
            instant_text = "[E] 瞬换 (按方向键确认!)"
            instant_color = NEON_YELLOW
        
        invincible_surface = self.font_small.render(invincible_text, True, invincible_color)
        instant_surface = self.font_small.render(instant_text, True, instant_color)
        
        self.screen.blit(invincible_surface, (bar_x, base_y))
        self.screen.blit(instant_surface, (bar_x, base_y + 25))
    
    def _draw_combo_display(self):
        combo_text = f"连击 x{self.combo}"
        multiplier_text = f"倍率 x{self.score_multiplier:.1f}"
        
        flash_intensity = 1.0
        if self.combo_flash_timer > 0:
            flash_progress = self.combo_flash_timer / COMBO_FLASH_DURATION
            flash_intensity = 0.5 + 0.5 * abs(math.sin(flash_progress * math.pi * 4))
        
        combo_color = NEON_ORANGE
        if self.combo >= 10:
            combo_color = NEON_PINK
        elif self.combo >= 5:
            combo_color = NEON_PURPLE
        
        alpha = int(255 * flash_intensity)
        display_color = (*combo_color[:3], alpha)
        
        combo_surface = self.font_medium.render(combo_text, True, display_color)
        multiplier_surface = self.font_small.render(multiplier_text, True, (*NEON_YELLOW[:3], alpha))
        
        combo_rect = combo_surface.get_rect(topright=(SCREEN_WIDTH - 20, 60))
        multiplier_rect = multiplier_surface.get_rect(topright=(SCREEN_WIDTH - 20, 95))
        
        if self.combo_flash_timer > 0 and self.combo >= 3:
            glow_size = 10 + int(flash_intensity * 10)
            glow_rect = combo_rect.inflate(glow_size, glow_size)
            glow_surface = pygame.Surface((glow_rect.width, glow_rect.height), pygame.SRCALPHA)
            pygame.draw.rect(glow_surface, (*combo_color[:3], 50), glow_surface.get_rect(), border_radius=10)
            self.screen.blit(glow_surface, glow_rect.topleft)
        
        self.screen.blit(combo_surface, combo_rect)
        self.screen.blit(multiplier_surface, multiplier_rect)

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
        
        max_combo_text = f"最大连击: {self.max_combo}"
        max_combo_color = NEON_ORANGE
        if self.max_combo >= 10:
            max_combo_color = NEON_PINK
        elif self.max_combo >= 5:
            max_combo_color = NEON_PURPLE
        max_combo_surface = self.font_small.render(max_combo_text, True, max_combo_color)
        max_combo_rect = max_combo_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100))
        self.screen.blit(max_combo_surface, max_combo_rect)
        
        perfect_text = f"完美闪避: {self.perfect_dodge_count}次"
        perfect_surface = self.font_small.render(perfect_text, True, NEON_GREEN)
        perfect_rect = perfect_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 130))
        self.screen.blit(perfect_surface, perfect_rect)
        
        time_text = f"存活时间: {int(self.game_time)}秒"
        time_surface = self.font_small.render(time_text, True, WHITE)
        time_rect = time_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 160))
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
            "  Q - 无敌技能 (消耗30能量, 冷却5秒)",
            "  E - 瞬间换轨 (消耗20能量, 冷却3秒)",
            "",
            "游戏机制:",
            f"  切换轨道有 {DRIFT_DELAY_MIN}-{DRIFT_DELAY_MAX} 秒延迟",
            f"  {TRACK_WARP_START_TIME}秒后轨道开始扭曲",
            "  游戏时间越长，速度越快",
            "  能量随时间自动恢复",
            "",
            "障碍类型:",
            "  红色 - 普通障碍",
            "  橙色 - 移动障碍 (左右漂移)",
            "  黄色 - 轨道封锁 (阻挡某一轨道)",
            "  青色 - 闪烁障碍 (周期性出现/消失)",
            "",
            "得分规则:",
            f"  存活时间越长分数越高",
            f"  完美闪避 +{PERFECT_DODGE_BONUS}分",
            f"  每存活{LONG_SURVIVAL_BONUS_INTERVAL}秒 +{LONG_SURVIVAL_BONUS}分",
            "  连续闪避可获得连击, 提高得分倍率",
            f"  最高连击倍率: {MAX_COMBO_MULTIPLIER}x"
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
