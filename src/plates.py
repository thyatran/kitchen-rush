"""Plate system: clean plates are needed to finish dishes, and served dishes
come back as dirty plates that have to be washed.

Plate cycle: clean (in storage) -> used for a dish -> served -> dirty plate
appears at Return after 3 seconds -> washed at Sink -> put back as clean.
Plates sitting in storage are just counted; a plate the chef is holding or
that's in the sink is a Plate object. Everything resets each round.
"""
from dataclasses import dataclass


@dataclass
class Plate:
    """A plate the chef is carrying or that's in the sink. state is 'dirty' or 'clean'."""
    state: str = 'dirty'

    @property
    def label(self):
        return f'{self.state} plate'


class PlateSupply:
    """Counts the plates for one round (the game starts with 3 clean plates)."""

    def __init__(self, count=3):
        self.clean = count          # clean plates in storage
        self.dirty = 0              # dirty plates waiting at the Return station
        self.pending_returns = []   # countdown (seconds) for each served plate on its way back

    def take_clean(self):
        """Use one clean plate for a new dish. Returns False if there are none."""
        if not self.clean:
            return False
        self.clean -= 1
        return True

    def return_dirty(self):
        """Put a dirty plate back at Return (e.g. if it's thrown in the trash)."""
        self.dirty += 1

    def schedule_return(self):
        """Called when a dish is served: its plate comes back dirty in 3 seconds."""
        self.pending_returns.append(3.0)

    def update(self, dt):
        """Count down the plates in transit and move finished ones to Return."""
        remaining = []
        for timer in self.pending_returns:
            timer -= dt
            # Tiny tolerance so floating-point rounding can't leave a plate stuck.
            if timer <= 1e-9:
                self.dirty += 1
            else:
                remaining.append(timer)
        self.pending_returns = remaining

    def collect_dirty(self):
        """Take a dirty plate from Return. Returns a Plate, or None if there aren't any."""
        if not self.dirty:
            return None
        self.dirty -= 1
        return Plate()

    def store_clean(self):
        """Add a clean plate back to storage."""
        self.clean += 1
