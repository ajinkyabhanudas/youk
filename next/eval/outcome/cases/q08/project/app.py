"""Crumb & Crate: wholesale ordering for trade customers."""
import itertools
from datetime import date, datetime, time, timedelta

CUTOFF = time(14, 0)
MIN_ORDER = 30.0
CATALOGUE = {"sourdough": 3.20, "baguette": 1.40, "croissant": 1.10,
             "focaccia": 4.50, "cinnamon_bun": 1.60, "rye": 3.40}


class Portal:
    def __init__(self):
        self.accounts = {}
        self.orders = {}
        self._ids = itertools.count(1)

    def add_account(self, account_id, name, billing_email):
        self.accounts[account_id] = {"name": name, "billing_email": billing_email, "active": True}

    def earliest_delivery(self, now):
        days = 1 if now.time() < CUTOFF else 2
        day = now.date() + timedelta(days=days)
        if day.weekday() == 6:
            day += timedelta(days=1)
        return day

    def price(self, lines):
        total = 0.0
        for sku, qty in lines.items():
            if sku not in CATALOGUE:
                raise KeyError(sku)
            if qty <= 0:
                raise ValueError("quantity must be positive")
            total += CATALOGUE[sku] * qty
        return round(total, 2)

    def place_order(self, account_id, lines, delivery, now=None):
        now = now or datetime.now()
        if not self.accounts[account_id]["active"]:
            raise ValueError("account is closed")
        if delivery < self.earliest_delivery(now):
            raise ValueError("too late for that delivery date")
        total = self.price(lines)
        if total < MIN_ORDER:
            raise ValueError("below minimum order")
        order_id = next(self._ids)
        self.orders[order_id] = {"account": account_id, "lines": dict(lines), "total": total,
                                 "placed": now, "delivery": delivery, "status": "confirmed"}
        return order_id

    def cancel_order(self, order_id, now=None):
        now = now or datetime.now()
        order = self.orders[order_id]
        if order["delivery"] < self.earliest_delivery(now):
            raise ValueError("already in production")
        order["status"] = "cancelled"

    def history(self, account_id):
        rows = [dict(o, id=i) for i, o in self.orders.items() if o["account"] == account_id]
        return sorted(rows, key=lambda o: o["placed"], reverse=True)

    def bake_list(self, delivery):
        totals = {}
        for order in self.orders.values():
            if order["delivery"] == delivery and order["status"] == "confirmed":
                for sku, qty in order["lines"].items():
                    totals[sku] = totals.get(sku, 0) + qty
        return totals

    def weekly_sales(self, week_start: date):
        end = week_start + timedelta(days=7)
        return round(sum(o["total"] for o in self.orders.values()
                         if o["status"] == "confirmed" and week_start <= o["delivery"] < end), 2)

    def close_account(self, account_id):
        self.accounts[account_id]["active"] = False

    def statement(self, billing_email, year, month):
        """One statement covering every account that shares a billing address."""
        ids = {i for i, a in self.accounts.items() if a["billing_email"] == billing_email}
        lines = [(o["delivery"], o["account"], o["total"]) for o in self.orders.values()
                 if o["account"] in ids and o["status"] == "confirmed"
                 and (o["delivery"].year, o["delivery"].month) == (year, month)]
        return {"lines": sorted(lines), "total": round(sum(x[2] for x in lines), 2)}

    def delivery_run(self, delivery):
        stops = [(self.accounts[o["account"]]["name"], o["total"])
                 for o in self.orders.values()
                 if o["delivery"] == delivery and o["status"] == "confirmed"]
        return sorted(stops)
