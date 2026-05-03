import pygame
import math
import random
from config import *
from utils import draw_neon_line, get_track_center


class Track:
    def __init__(self, index):
        self.index = index
        self.x = get_track_center(index)
        self.warp_offset = 0
        self.warp_phase = random.uniform(0, 2 * math.pi)
        self.current_x = self.x
        self.color_index = index % len(NEON_COLORS)
        self.color = NEON_COLORS[self.color_index]

    def update(self, game_time, dt):
        if game_time >= TRACK_WARP_START_TIME:
            warp_factor = min((game_time - TRACK_WARP_START_TIME) / 60, 1.0)
            amplitude = TRACK_WARP_AMPLITUDE * warp_factor
            frequency = TRACK_WARP_FREQUENCY * (1 + warp_factor)
            self.warp_offset = math.sin(game_time * frequency + self.warp_phase) * amplitude
        else:
            self.warp_offset = 0
        
        self.current_x = self.x + self.warp_offset

    def draw(self, surface):
        track_left = self.current_x - TRACK_WIDTH // 2
        track_right = self.current_x + TRACK_WIDTH // 2
        
        for i in range(5):
            alpha = 30 + i * 20
            glow_color = (*self.color[:3], alpha)
            offset = (4 - i) * 2
            pygame.draw.line(
                surface, glow_color,
                (track_left - offset, 0),
                (track_left - offset, SCREEN_HEIGHT),
                2
            )
            pygame.draw.line(
                surface, glow_color,
                (track_right + offset, 0),
                (track_right + offset, SCREEN_HEIGHT),
                2
            )
        
        draw_neon_line(
            surface, self.color,
            (track_left, 0), (track_left, SCREEN_HEIGHT),
            width=TRACK_GLOW_WIDTH, glow=True
        )
        draw_neon_line(
            surface, self.color,
            (track_right, 0), (track_right, SCREEN_HEIGHT),
            width=TRACK_GLOW_WIDTH, glow=True
        )
        
        if self.index < NUM_TRACKS - 1:
            self._draw_center_divider(surface)

    def _draw_center_divider(self, surface):
        next_track = get_track_center(self.index + 1)
        divider_x = (self.current_x + next_track) // 2
        
        dash_length = 30
        gap_length = 20
        total_length = SCREEN_HEIGHT
        
        for y in range(0, total_length, dash_length + gap_length):
            dash_color = (*self.color[:3], 100)
            pygame.draw.line(
                surface, dash_color,
                (divider_x, y), (divider_x, min(y + dash_length, total_length)),
                2
            )


class TrackSystem:
    def __init__(self):
        self.tracks = [Track(i) for i in range(NUM_TRACKS)]
        self.background_offset = 0
        self.speed = INITIAL_SPEED

    def update(self, game_time, current_speed, dt):
        self.speed = current_speed
        self.background_offset = (self.background_offset + current_speed * 2) % 100
        
        for track in self.tracks:
            track.update(game_time, dt)

    def draw(self, surface):
        self._draw_background(surface)
        
        for track in self.tracks:
            track.draw(surface)

    def _draw_background(self, surface):
        surface.fill(DARK_GRAY)
        
        grid_color = (*NEON_BLUE[:3], 30)
        grid_spacing = 50
        
        offset_y = int(self.background_offset)
        for y in range(-grid_spacing + offset_y, SCREEN_HEIGHT + grid_spacing, grid_spacing):
            pygame.draw.line(surface, grid_color, (0, y), (SCREEN_WIDTH, y), 1)
        
        for x in range(0, SCREEN_WIDTH, grid_spacing * 2):
            pygame.draw.line(surface, grid_color, (x, 0), (x, SCREEN_HEIGHT), 1)

    def get_track_center(self, track_index):
        if 0 <= track_index < len(self.tracks):
            return self.tracks[track_index].current_x
        return get_track_center(track_index)

    def get_track_count(self):
        return NUM_TRACKS

    def is_valid_track(self, track_index):
        return 0 <= track_index < NUM_TRACKS
