import random

DEFAULT_SPREAD = 20
DEFAULT_MIN_VOLUME = 1
DEFAULT_MAX_VOLUME = 10


# Trades randomly
class NoiseAgent:
    def __init__(self, order_book, action_probability=0.2):
        self.order_book = order_book
        self.action_probability = action_probability

    def act(self, step):
        if random.random() < self.action_probability:
            best_buy = self.order_book.get_best_buy().price
            best_sell = self.order_book.get_best_sell().price

            lower = max(best_buy - DEFAULT_SPREAD, 1)
            upper = max(best_sell + DEFAULT_SPREAD, 1) + 1
            price = random.randint(lower, upper)
            volume = random.randint(DEFAULT_MIN_VOLUME, DEFAULT_MAX_VOLUME)
            order_func = random.choice(
                [self.order_book.place_buy_limit_order, self.order_book.place_sell_limit_order]
            )

            order_func(price, volume)

# Buys if undervalued, sells if overvalued
class ValueAgent:
    def __init__(self, order_book, oracle, order_size=2):
        self.order_book = order_book
        self.oracle = oracle
        self.order_size = order_size

    def act(self, step):
        fair_value = self.oracle[step]
        best_sell = self.order_book.get_best_sell().price
        best_buy = self.order_book.get_best_buy().price

        if best_sell < fair_value:
            self.order_book.place_buy_limit_order(best_sell, self.order_size)
        if best_buy > fair_value:
            self.order_book.place_sell_limit_order(best_buy, self.order_size)

# Places big disruptive order at set time step
class ImpactAgent:
    def __init__(self, order_book, volume, impact_step, impact_premium=15):
        self.order_book = order_book
        self.volume = volume
        self.impact_step = impact_step
        self.impact_premium = impact_premium

    def act(self, step):
        if step == self.impact_step:
            price = self.order_book.get_best_sell().price + self.impact_premium
            self.order_book.place_buy_limit_order(price, self.volume)
