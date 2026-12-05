"""Kitchen stations and what happens when the chef presses E at each one.

Station kinds:
    source   - gives out one raw ingredient (Bun, Patty, Lettuce, Tomato, Mushroom)
    cut      - chops lettuce or tomato (2 seconds)
    stove    - cooks patty, tomato or mushroom (4 seconds)
    assembly - combines ingredients into a dish and uses up a clean plate
    serve    - hands a dish to a matching order for points
    return   - where dirty plates come back after serving
    sink     - washes a dirty plate (3 seconds)
    trash    - throws away whatever the chef is holding
"""
import pygame
from src.ingredient import Ingredient, Dish
from src.plates import Plate


class Station:
    """One station on the map. kind decides how it behaves (see list above)."""

    def __init__(self, name, kind, rect, source=None):
        self.name, self.kind, self.rect, self.source = name, kind, pygame.Rect(rect), source
        self.item = None      # item being chopped / cooked / washed
        self.remaining = 0    # seconds left on that job (0 = not working)
        self.parts = []       # ingredients placed on an assembly counter so far
        self.dish = None      # finished dish waiting on an assembly counter
        self.duration = 0     # total time of the current job, for the progress bar

    def update(self, dt):
        """Count down the current job. When it finishes, the item changes state."""
        if self.remaining > 0:
            self.remaining = max(0, self.remaining - dt)
            if self.remaining == 0:
                self.item.state = {'cut': 'chopped', 'stove': 'cooked', 'sink': 'clean'}[self.kind]

    def interact(self, chef, recipes, orders, scoring, plates):
        """Handle the chef pressing E here.

        What happens depends on the station kind and what the chef is
        holding. Returns a message that's shown at the bottom of the screen.
        """
        held = chef.carrying
        # Ingredient bins: hand out a raw ingredient if the chef's hands are empty.
        if self.kind == 'source':
            if held is None:
                chef.carrying = Ingredient(self.source)
                return f'Picked up raw {self.source}.'
            return 'Hands full. Place or discard your item first.'
        # Trash: throw away the held item. Plates (and the plate under a dish)
        # go back into the supply so the player can't run out by accident.
        if self.kind == 'trash':
            if isinstance(held, Plate) and held.state == 'dirty':
                plates.return_dirty()
            elif isinstance(held, (Dish, Plate)):
                plates.store_clean()
            if held is not None:
                chef.carrying = None
                return 'Item discarded.'
            return 'Nothing carried to discard.'
        # Return: pick up dirty plates here, or drop off clean ones.
        if self.kind == 'return':
            if held is None:
                chef.carrying = plates.collect_dirty()
                return 'Picked up a dirty plate.' if chef.carrying else 'No dirty plates to collect.'
            if isinstance(held, Plate) and held.state == 'clean':
                plates.store_clean()
                chef.carrying = None
                return 'Clean plate returned to storage.'
            return 'Collect dirty plates here, or return a clean plate.'
        # Sink: put in a dirty plate, wait 3 seconds, then take out a clean one.
        if self.kind == 'sink':
            if self.remaining:
                return f'Washing: {self.remaining:.1f}s.'
            if self.item is not None:
                if held is None:
                    chef.carrying, self.item = self.item, None
                    return 'Picked up clean plate. Return it to assembly or return area.'
                return 'Hands full; pick up the clean plate first.'
            if isinstance(held, Plate) and held.state == 'dirty':
                self.item, chef.carrying = held, None
                self.remaining = self.duration = 3
                return 'Washing plate.'
            return 'Bring a dirty plate to wash.'
        # Cutting board and stove: same flow, different allowed ingredients and times.
        # 1) busy -> show time left, 2) done -> chef picks it up, 3) empty -> start a job.
        if self.kind in ('cut', 'stove'):
            if self.remaining > 0:
                return f'{self.name} working: {self.remaining:.1f}s.'
            if self.item is not None:
                if held is None:
                    chef.carrying, self.item = self.item, None
                    return f'Picked up {chef.carrying.label}.'
                return 'Hands full; pick up the finished ingredient first.'
            allowed = {'cut': {'lettuce', 'tomato'}, 'stove': {'patty', 'tomato', 'mushroom'}}
            if isinstance(held, Ingredient) and held.state == 'raw' and held.name in allowed[self.kind]:
                self.item, chef.carrying = held, None
                self.remaining = 2 if self.kind == 'cut' else 4
                self.duration = self.remaining
                return f'{self.name} started.'
            return f'This {self.name.lower()} cannot process that item.'
        # Assembly: add ingredients one at a time. When they make a full recipe,
        # a clean plate is used and the dish appears on the counter.
        if self.kind == 'assembly':
            if isinstance(held, Plate) and held.state == 'clean':
                plates.store_clean()
                chef.carrying = None
                return 'Clean plate returned to storage.'
            if self.dish is not None:
                if held is None:
                    chef.carrying, self.dish = self.dish, None
                    return f'Picked up {chef.carrying.name}. Take it to Serve.'
                return 'Hands full; pick up the finished dish first.'
            if isinstance(held, Ingredient):
                if not recipes.can_add(self.parts, held):
                    return 'Ingredient does not fit the current recipe.'
                dish = recipes.match([*self.parts, held])
                # If this ingredient would finish the dish but there's no clean
                # plate, the chef keeps holding it until a plate is returned.
                if dish and not plates.take_clean():
                    return 'No clean plates! Wash and return a plate first.'
                self.parts.append(held)
                chef.carrying = None
                if dish:
                    self.parts.clear()
                    self.dish = Dish(dish)
                    return f'{dish} assembled! Press E to pick it up.'
                return 'Added ingredient. Add another, or press R to clear assembly.'
            return 'Carry an ingredient here to add it. R clears assembly.'
        # Serve: give a dish to a matching order, earn points, and send the
        # plate back to Return as a dirty plate.
        if self.kind == 'serve':
            if not isinstance(held, Dish):
                return 'Only a finished dish can be served.'
            if orders.serve_order(held.name):
                chef.carrying = None
                plates.schedule_return()
                scoring['score'] += scoring['reward']
                return f'Served {held.name}! +{scoring["reward"]} points.'
            return 'No matching active order. Keep or discard the dish.'
        return ''
