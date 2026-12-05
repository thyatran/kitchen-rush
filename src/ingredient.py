"""Data classes for the things the chef can carry: ingredients and finished dishes."""
from dataclasses import dataclass


@dataclass
class Ingredient:
    """One ingredient, e.g. Ingredient('tomato').

    state starts as 'raw' and is changed by stations: the cutting board
    makes it 'chopped' and the stove makes it 'cooked'. Recipes check both
    the name and the state.
    """
    name: str
    state: str = 'raw'

    @property
    def label(self):
        """Text shown in the HUD, e.g. 'chopped tomato'."""
        return f'{self.state} {self.name}'


@dataclass
class Dish:
    """A finished, plated recipe (e.g. Dish('Burger')) that can be served."""
    name: str

    @property
    def label(self):
        """Text shown in the HUD; for a dish this is just its name."""
        return self.name
