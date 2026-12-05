"""Customer orders: each order asks for one dish and has a countdown timer."""
import random


class Order:
    """A single customer order for one dish (e.g. 'Soup')."""

    def __init__(self, dish, time_limit=30):
        self.dish = dish
        self.time_remaining = float(time_limit)
        self.completed = False

    def update(self, dt):
        """Count the timer down, stopping at 0."""
        self.time_remaining = max(0, self.time_remaining - dt)

    def is_expired(self):
        return self.time_remaining <= 0

    def complete(self, dish):
        """Mark the order done if dish matches and time hasn't run out."""
        if not self.completed and not self.is_expired() and dish == self.dish:
            self.completed = True
            return True
        return False


class OrderManager:
    """Keeps the list of active orders (at most max_orders at once).

    A new random order is added every spawn_interval seconds. The level
    settings in data/levels.json control the interval and time limit, which
    is how Level 2 gets harder.
    """

    def __init__(self, dishes, spawn_interval=10, time_limit=60, max_orders=3):
        self.orders = []
        self.dishes = list(dishes)
        self.spawn_interval = spawn_interval
        self.time_limit = time_limit
        self.spawn_timer = 0
        self.max_orders = max_orders

    def add_order(self):
        """Add a random order unless the order bar is already full."""
        if len(self.orders) < self.max_orders:
            self.orders.append(Order(random.choice(self.dishes), self.time_limit))

    def update(self, dt):
        """Tick all order timers, remove finished/expired ones and spawn new ones.

        Returns how many orders expired this frame so the game can take
        points off for each one.
        """
        for order in self.orders:
            order.update(dt)
        expired = sum(order.is_expired() for order in self.orders)
        self.orders = [order for order in self.orders if not order.is_expired() and not order.completed]
        # A while loop (not if) so a long frame can't skip a spawn.
        self.spawn_timer += dt
        while self.spawn_timer >= self.spawn_interval:
            self.spawn_timer -= self.spawn_interval
            self.add_order()
        return expired

    def serve_order(self, dish):
        """Complete the first active order for this dish. Returns True if one matched."""
        for order in self.orders:
            if order.complete(dish):
                self.orders.remove(order)
                return True
        return False
