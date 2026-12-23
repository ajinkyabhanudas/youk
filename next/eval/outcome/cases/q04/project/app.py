"""Tallybird: invoices, expenses and bank import for freelancers."""
import itertools
from datetime import date, timedelta

HOME_CURRENCY = "GBP"
PAYMENT_TERMS_DAYS = 14
CATEGORIES = {"trainline": "travel", "adobe": "software", "staples": "office",
              "shell": "travel", "github": "software"}


class Tallybird:
    def __init__(self):
        self.accounts = {}
        self.invoices = {}
        self.expenses = []
        self._ids = itertools.count(1)

    def sign_up(self, email, name):
        account_id = next(self._ids)
        self.accounts[account_id] = {"email": email, "name": name, "bank": None,
                                     "clients": set(), "cancelled_on": None}
        return account_id

    def connect_bank(self, account_id, bank_name):
        """Called from the Settings page."""
        self.accounts[account_id]["bank"] = bank_name

    def add_client(self, account_id, client):
        self.accounts[account_id]["clients"].add(client)

    def create_invoice(self, account_id, client, amount, issued):
        if amount <= 0:
            raise ValueError("amount must be positive")
        if client not in self.accounts[account_id]["clients"]:
            raise KeyError("unknown client")
        invoice_id = next(self._ids)
        self.invoices[invoice_id] = {"account": account_id, "client": client, "amount": amount,
                                     "currency": HOME_CURRENCY, "issued": issued,
                                     "due": issued + timedelta(days=PAYMENT_TERMS_DAYS),
                                     "paid": False}
        return invoice_id

    def mark_paid(self, invoice_id):
        self.invoices[invoice_id]["paid"] = True

    def overdue(self, account_id, today=None):
        today = today or date.today()
        return [i for i, inv in self.invoices.items()
                if inv["account"] == account_id and not inv["paid"] and inv["due"] < today]

    def categorise(self, description):
        text = description.lower()
        for key, category in CATEGORIES.items():
            if key in text:
                return category
        return "uncategorised"

    def add_expense(self, account_id, description, amount, when, source="manual"):
        self.expenses.append({"account": account_id, "description": description,
                              "amount": amount, "date": when, "source": source,
                              "category": self.categorise(description)})

    def import_bank(self, account_id, transactions):
        if not self.accounts[account_id]["bank"]:
            raise RuntimeError("no bank connected")
        seen = {(e["date"], e["description"], e["amount"])
                for e in self.expenses if e["account"] == account_id}
        added = 0
        for when, description, amount in transactions:
            if (when, description, amount) not in seen:
                self.add_expense(account_id, description, amount, when, source="bank")
                added += 1
        return added

    def profit(self, account_id):
        income = sum(i["amount"] for i in self.invoices.values()
                     if i["account"] == account_id and i["paid"])
        spent = sum(e["amount"] for e in self.expenses if e["account"] == account_id)
        return round(income - spent, 2)

    def cancel(self, account_id, when=None):
        self.accounts[account_id]["cancelled_on"] = when or date.today()
