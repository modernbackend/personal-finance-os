"""Small deterministic keyword rules engine; uncertain matches stay for review."""
from __future__ import annotations
import sqlite3

DEFAULT_RULES = {
    "Groceries": ("grocery", "supermarket", "dmart", "bigbasket", "zepto"),
    "Dining": ("restaurant", "swiggy", "zomato", "cafe"),
    "Transport": ("uber", "ola", "rapido", "fuel", "petrol"),
    "Utilities": ("electricity", "broadband", "water bill", "mobile recharge"),
    "Shopping": ("amazon", "flipkart", "myntra"),
    "Salary": ("salary", "payroll"),
}


def categorize(description: str, rules: dict[str, tuple[str, ...]] = DEFAULT_RULES) -> tuple[str | None, str]:
    text = description.casefold()
    matches = [category for category, terms in rules.items()
               if any(term.casefold() in text for term in terms)]
    if len(matches) == 1:
        return matches[0], "probable"
    if len(matches) > 1:
        return None, "needs_review"
    return None, "unclassified"


def seed_categories(db: sqlite3.Connection) -> None:
    for name in DEFAULT_RULES:
        db.execute("INSERT OR IGNORE INTO categories(name,category_type) VALUES(?,?)",
                   (name, "income" if name == "Salary" else "expense"))
