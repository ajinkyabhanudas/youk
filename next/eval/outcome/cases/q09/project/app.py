"""Accounts, setup and invoicing for Tallybook."""
import datetime as dt
import itertools

TRIAL = dt.timedelta(days=14)
SETUP_FIELDS = ("business_name", "address", "bank_details", "tax_status")


class Tallybook:
    def __init__(self):
        self.accounts = {}
        self.invoices = {}
        self._numbers = itertools.count(1)

    def sign_up(self, email, today, landing_page="/"):
        if email in self.accounts:
            raise ValueError("account exists")
        self.accounts[email] = {
            "created": today, "landing_page": landing_page, "profile": {}, "paid": False,
        }

    def save_profile(self, email, **fields):
        unknown = set(fields) - set(SETUP_FIELDS)
        if unknown:
            raise ValueError("unknown fields: %s" % ", ".join(sorted(unknown)))
        self.accounts[email]["profile"].update(fields)

    def setup_complete(self, email):
        profile = self.accounts[email]["profile"]
        return all(profile.get(f) for f in SETUP_FIELDS)

    def create_invoice(self, email, client, lines, today):
        if not self.can_use(email, today):
            raise PermissionError("trial has ended")
        if not lines:
            raise ValueError("an invoice needs at least one line")
        number = next(self._numbers)
        self.invoices[number] = {
            "account": email, "client": client, "lines": list(lines),
            "issued": today, "paid_on": None,
        }
        return number

    def total(self, number):
        return round(sum(qty * price for _, qty, price in self.invoices[number]["lines"]), 2)

    def mark_paid(self, number, when):
        self.invoices[number]["paid_on"] = when

    def outstanding(self, email):
        return round(sum(
            self.total(n) for n, inv in self.invoices.items()
            if inv["account"] == email and inv["paid_on"] is None
        ), 2)

    def overdue_invoices(self, email, today, terms_days=30):
        limit = today - dt.timedelta(days=terms_days)
        return sorted(
            n for n, inv in self.invoices.items()
            if inv["account"] == email and inv["paid_on"] is None and inv["issued"] < limit
        )

    def clients(self, email):
        return sorted({inv["client"] for inv in self.invoices.values() if inv["account"] == email})

    def export_csv(self, email):
        rows = ["number,client,issued,total,paid_on"]
        for n, inv in sorted(self.invoices.items()):
            if inv["account"] == email:
                paid = inv["paid_on"].isoformat() if inv["paid_on"] else ""
                client = '"%s"' % inv["client"].replace('"', '""')
                rows.append("%d,%s,%s,%.2f,%s" % (n, client, inv["issued"], self.total(n), paid))
        return "\n".join(rows)

    def can_use(self, email, today):
        account = self.accounts[email]
        return account["paid"] or today <= account["created"] + TRIAL

    def subscribe(self, email):
        self.accounts[email]["paid"] = True

    def conversion_rate(self, start, end):
        cohort = [a for a in self.accounts.values() if start <= a["created"] <= end]
        if not cohort:
            return 0.0
        return sum(a["paid"] for a in cohort) / len(cohort)
