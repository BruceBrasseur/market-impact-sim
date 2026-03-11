import heapq


class Order:
    def __init__(self, price, volume, is_buy):
        self.price = price
        self.volume = volume
        self.is_buy = is_buy  # True for buy orders, False for sell orders

    def __lt__(self, other):
        if self.is_buy:
            return self.price > other.price
        return self.price < other.price

    def __str__(self):
        return str(self.price)

    def __repr__(self):
        return str(self.price)


class OrderBook:
    def __init__(self):
        self.buy_orders = []  # Max heap for buy orders
        self.sell_orders = []  # Min heap for sell orders
        self.last_traded_price = None
        self.hist_bids = []
        self.hist_asks = []

    def place_buy_limit_order(self, price, volume):
        order = Order(price, volume, True)
        heapq.heappush(self.buy_orders, order)
        self.resolve()

    def place_sell_limit_order(self, price, volume):
        order = Order(price, volume, False)
        heapq.heappush(self.sell_orders, order)
        self.resolve()

    def get_best_buy(self):
        if self.buy_orders:
            return self.buy_orders[0]
        return Order(1, 0, True)

    def get_best_sell(self):
        if self.sell_orders:
            return self.sell_orders[0]
        return Order(300, 0, False)

    def get_mid_price(self):
        if self.buy_orders and self.sell_orders:
            return (self.buy_orders[0].price + self.sell_orders[0].price) / 2

    def get_last_traded_price(self):
        return self.last_traded_price

    def resolve(self):
        while self.buy_orders and self.sell_orders:
            best_buy = self.buy_orders[0]
            best_sell = self.sell_orders[0]

            # check if the top buy and sell orders can be matched
            if best_buy.price >= best_sell.price:
                trade_volume = min(best_buy.volume, best_sell.volume)
                self.last_traded_price = best_sell.price

                # update the volumes of the orders
                best_buy.volume -= trade_volume
                best_sell.volume -= trade_volume

                # remove the order from the heap if it's fully executed
                if best_buy.volume == 0:
                    heapq.heappop(self.buy_orders)
                if best_sell.volume == 0:
                    heapq.heappop(self.sell_orders)
            else:
                break  # no more matches possible

        self.hist_bids.append(self.get_best_buy().price)
        self.hist_asks.append(self.get_best_sell().price)

    def print_order_book_state(self):
        print('Current Order Book State:')
        print('Buy Orders:')
        for order in sorted(self.buy_orders, reverse=True):
            print(f'    Price: {order.price}, Volume: {order.volume}')
        print('Sell Orders:')
        for order in sorted(self.sell_orders):
            print(f'    Price: {order.price}, Volume: {order.volume}')

