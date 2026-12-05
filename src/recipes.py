"""Loads the recipes from data/recipes.json and checks ingredients against them."""
import json
from collections import Counter
from pathlib import Path


class RecipeBook:
    """All recipes in the game, keyed by dish name.

    Each recipe is a list of {'name': ..., 'state': ...} entries, for example
    Burger = raw bun + cooked patty. Ingredients are compared with a Counter
    of (name, state) pairs, so the order they are added in doesn't matter.
    """

    def __init__(self, path):
        self.recipes = json.loads(Path(path).read_text())

    def match(self, ingredients):
        """Return the dish name if the ingredients exactly make a recipe, else None."""
        actual = Counter((item.name, item.state) for item in ingredients)
        for name, requirements in self.recipes.items():
            expected = Counter((item['name'], item['state']) for item in requirements)
            if actual == expected:
                return name
        return None

    def can_add(self, ingredients, candidate):
        """Return True if adding candidate still fits inside at least one recipe.

        Used by the assembly counter so the player can't pile on ingredients
        that could never become a dish (like a raw tomato on a bun).
        """
        # Counter subtraction leaves only what's "extra" compared to a recipe.
        # If nothing is left over for some recipe, the ingredients are still valid.
        actual = Counter((item.name, item.state) for item in [*ingredients, candidate])
        return any(not (actual - Counter((i['name'], i['state']) for i in recipe))
                   for recipe in self.recipes.values())
