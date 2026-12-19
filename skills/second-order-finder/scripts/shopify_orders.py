"""Read a Shopify orders CSV export. Standard library only."""
import csv
import sys
from collections import defaultdict
from datetime import date, datetime

SKIP_STATUS = {"voided", "refunded", "pending", "expired"}


def _num(v):
    try:
        return float((v or "0").replace(",", "").strip() or 0)
    except ValueError:
        return 0.0


def _date(v):
    v = (v or "").strip()
    try:
        return datetime.strptime(v[:10], "%Y-%m-%d").date()
    except ValueError:
        return None


def load(path):
    """Return (orders, notes). One dict per paid order, oldest first."""
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        cols = set(reader.fieldnames or [])
        missing = {"Name", "Email", "Created at", "Total"} - cols
        if missing:
            sys.exit("This doesn't look like a Shopify orders export. Missing columns: "
                     + ", ".join(sorted(missing)))
        # An order with several products spans several rows. Only the first row
        # carries the order total, date and status; later rows add products.
        grouped = {}
        for row in reader:
            if (row.get("Name") or "").strip():
                grouped.setdefault(row["Name"].strip(), []).append(row)

    orders, skipped = [], defaultdict(int)
    for name, rows in grouped.items():
        def first(*keys):
            for k in keys:
                for r in rows:
                    if (r.get(k) or "").strip():
                        return r[k].strip()
            return ""

        when = _date(first("Created at"))
        who = first("Email").lower()
        if first("Cancelled at", "Canceled at"):
            skipped["cancelled"] += 1
        elif first("Financial Status").lower() in SKIP_STATUS:
            skipped["unpaid or fully refunded"] += 1
        elif not who:
            skipped["no email"] += 1
        elif not when:
            skipped["unreadable date"] += 1
        else:
            orders.append({
                "name": name, "email": who, "date": when,
                "total": _num(first("Total")) - _num(first("Refunded Amount")),
                "marketing": first("Accepts Marketing").lower() == "yes",
                "currency": first("Currency"),
                "items": list(dict.fromkeys(
                    r["Lineitem name"].strip() for r in rows
                    if (r.get("Lineitem name") or "").strip())),
            })
    if not orders:
        sys.exit("No usable orders found in this file.")
    if len({o["currency"] for o in orders if o["currency"]}) > 1:
        sys.exit("This file mixes currencies. Split it by currency and run each part.")
    orders.sort(key=lambda o: (o["date"], o["name"]))
    return orders, dict(skipped)


def by_customer(orders):
    people = defaultdict(list)
    for o in orders:
        people[o["email"]].append(o)
    return people


def day(v):
    return date.fromisoformat(v)
