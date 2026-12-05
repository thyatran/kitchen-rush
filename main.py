"""Entry point for Kitchen Rush. Run with: python3 main.py

Sets up the Pygame window and runs the main game loop. All of the actual
game logic lives in GameManager (src/game_manager.py); this file just
feeds it time, keyboard input and events, then shows each new frame.
"""
import pygame
from src.game_manager import GameManager, WIDTH, HEIGHT


def main():
    """Open the window and run the game loop until the player closes it."""
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption('Kitchen Rush')
    clock = pygame.time.Clock()
    game = GameManager(screen)
    running = True
    while running:
        # Cap the game at 60 FPS. dt is the time since the last frame in
        # seconds, so timers and movement run at the same speed on any computer.
        dt = clock.tick(60) / 1000
        # Held keys (movement) are read every frame...
        game.update(dt, pygame.key.get_pressed())
        # ...while single key presses (E, Q, Tab, typing a name) come in as events.
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            else:
                game.handle_event(event)
        game.draw()
        pygame.display.flip()
    pygame.quit()


if __name__ == '__main__':
    main()
