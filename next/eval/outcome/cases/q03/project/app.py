"""Wholesale ordering for Millstone Bakery."""
import datetime as dt

CUTOFF = dt.time(16, 0)

CATALOGUE = {
    "sourdough": 3.10,
    "baguette": 1.20,
    "focaccia": 4.00,
    "croissant": 1.05,
    "cinnamon_bun": 1.35,
    "rye": 3.40,
}


class OrderError(Exception):
    pass


class Bakery:
    def __init__(self):
        self.cafes = {}
        self.orders = []
        self.rotas = {}

    def add_cafe(self, cafe_id, name, address):
        self.cafes[cafe_id] = {"name": name, "address": address, "notes": ""}

    def place_order(self, cafe_id, delivery_date, lines, now, via="form"):
        self._check_cafe(cafe_id)
        deadline = dt.datetime.combine(delivery_date - dt.timedelta(days=1), CUTOFF)
        if now > deadline:
            raise OrderError("past the cut-off for that day")
        self._check_lines(lines)
        if self.order_for(cafe_id, delivery_date):
            raise OrderError("there is already an order for that day")
        order = {"cafe": cafe_id, "date": delivery_date, "lines": dict(lines), "via": via}
        self.orders.append(order)
        return order

    def order_for(self, cafe_id, delivery_date):
        for order in self.orders:
            if order["cafe"] == cafe_id and order["date"] == delivery_date:
                return order
        return None

    def history(self, cafe_id, limit=10):
        mine = [o for o in self.orders if o["cafe"] == cafe_id]
        return sorted(mine, key=lambda o: o["date"], reverse=True)[:limit]

    def total(self, order):
        return round(sum(CATALOGUE[item] * qty for item, qty in order["lines"].items()), 2)

    # Account -> Delivery preferences

    def set_delivery_note(self, cafe_id, note):
        self._check_cafe(cafe_id)
        self.cafes[cafe_id]["notes"] = note.strip()

    def set_rota(self, cafe_id, weekday, lines):
        """Rota for one weekday (0 = Monday). Empty lines clears it."""
        self._check_cafe(cafe_id)
        if not lines:
            self.rotas.pop((cafe_id, weekday), None)
            return
        self._check_lines(lines)
        self.rotas[(cafe_id, weekday)] = dict(lines)

    def run_rotas(self, delivery_date, now):
        made = []
        for (cafe_id, weekday), lines in self.rotas.items():
            if weekday == delivery_date.weekday() and not self.order_for(cafe_id, delivery_date):
                made.append(self.place_order(cafe_id, delivery_date, lines, now, via="rota"))
        return made

    def _check_cafe(self, cafe_id):
        if cafe_id not in self.cafes:
            raise OrderError("unknown cafe")

    def _check_lines(self, lines):
        if not lines:
            raise OrderError("order is empty")
        for item, qty in lines.items():
            if item not in CATALOGUE or qty <= 0:
                raise OrderError("bad line: %s" % item)
