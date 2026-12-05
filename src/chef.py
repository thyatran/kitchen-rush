"""The player character: movement, collisions and the chef drawing."""
import pygame


class Chef:
    """The chef the player controls.

    rect is the 32x32 collision box. pos keeps the exact (decimal) position so
    slow movement isn't lost to rounding. carrying is whatever the chef is
    holding: an Ingredient, Dish, Plate or None.
    """

    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 32, 32)
        self.pos = pygame.Vector2(x, y)
        self.speed = 200  # pixels per second
        self.carrying = None
        self.facing = 1  # 1 = right, -1 = left; only affects drawing

    def move(self, keys, obstacles, bounds, dt):
        """Move with WASD/arrow keys, without walking through obstacles or out of bounds."""
        # -1, 0 or 1 on each axis depending on which keys are held.
        dx = int(bool(keys[pygame.K_d] or keys[pygame.K_RIGHT])) - int(bool(keys[pygame.K_a] or keys[pygame.K_LEFT]))
        dy = int(bool(keys[pygame.K_s] or keys[pygame.K_DOWN])) - int(bool(keys[pygame.K_w] or keys[pygame.K_UP]))
        if dx:
            self.facing = dx
        direction = pygame.Vector2(dx, dy)
        # Normalize so moving diagonally isn't faster than moving straight.
        if direction.length_squared():
            direction.normalize_ip()
        # Move in small steps, one axis at a time. If a step hits something we
        # undo just that axis, so the chef can slide along walls instead of sticking.
        steps = max(1, int(self.speed * dt / 4) + 1)
        for _ in range(steps):
            for axis in (0, 1):
                old = self.pos[axis]
                self.pos[axis] += direction[axis] * self.speed * dt / steps
                self.rect.topleft = (round(self.pos.x), round(self.pos.y))
                if not bounds.contains(self.rect) or any(self.rect.colliderect(o) for o in obstacles):
                    self.pos[axis] = old
                    self.rect.topleft = (round(self.pos.x), round(self.pos.y))

    def draw(self, screen):
        """Draw a little chef: toque, face, white jacket, apron and legs.

        The collision box is still self.rect (32x32); the hat pokes a few
        pixels above it purely for looks.
        """
        r = self.rect
        cx, top, f = r.centerx, r.top, self.facing
        skin, white, outline = (240, 196, 160), (250, 250, 245), (60, 60, 60)

        # Shadow
        pygame.draw.ellipse(screen, (70, 70, 70), (r.x + 5, r.bottom - 4, 22, 6))
        # Legs and shoes
        for lx in (cx - 7, cx + 2):
            pygame.draw.rect(screen, (45, 45, 55), (lx, r.bottom - 9, 5, 8))
            pygame.draw.rect(screen, (25, 25, 25), (lx - 1, r.bottom - 3, 7, 3), border_radius=1)
        # Arms (behind the jacket) with hands
        for side in (-1, 1):
            pygame.draw.line(screen, white, (cx + side * 8, top + 16), (cx + side * 12, top + 23), 5)
            pygame.draw.circle(screen, skin, (cx + side * 12, top + 24), 3)
        # Chef jacket
        body = pygame.Rect(cx - 9, top + 13, 18, 14)
        pygame.draw.rect(screen, white, body, border_radius=5)
        pygame.draw.rect(screen, outline, body, 1, border_radius=5)
        # Apron and double-breasted buttons
        pygame.draw.rect(screen, (90, 140, 200), (cx - 6, top + 19, 12, 9), border_radius=2)
        for by in (top + 15, top + 18):
            pygame.draw.circle(screen, outline, (cx - 3, by), 1)
            pygame.draw.circle(screen, outline, (cx + 3, by), 1)
        # Red neckerchief
        pygame.draw.polygon(screen, (205, 50, 45), [(cx - 5, top + 13), (cx + 5, top + 13), (cx, top + 17)])
        # Head
        pygame.draw.circle(screen, skin, (cx, top + 7), 7)
        pygame.draw.circle(screen, outline, (cx, top + 7), 7, 1)
        # Eyes look the way the chef is facing
        for ex in (-3, 3):
            pygame.draw.circle(screen, (30, 30, 30), (cx + ex + f * 2, top + 7), 1)
        # Mustache
        pygame.draw.line(screen, (90, 60, 40), (cx - 3 + f * 2, top + 10), (cx + 3 + f * 2, top + 10), 2)
        # Toque (chef hat): puffy top + band
        for hx, hy, hr in ((-5, -5, 5), (5, -5, 5), (0, -8, 6)):
            pygame.draw.circle(screen, white, (cx + hx, top + hy), hr)
            pygame.draw.circle(screen, (200, 200, 195), (cx + hx, top + hy), hr, 1)
        pygame.draw.rect(screen, white, (cx - 7, top - 4, 14, 5))
        pygame.draw.rect(screen, (200, 200, 195), (cx - 7, top - 4, 14, 5), 1)
