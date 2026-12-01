"""Command-line interface for the local PFOS ledger."""
from __future__ import annotations
import argparse
import json
import os
import sqlite3
from pathlib import Path

from .db import initialize, connect
from .ledger import create_account, list_accounts, list_transactions
from .importers.csv_import import import_csv


def _database(args) -> str:
    return args.database or os.environ.get("PFOS_DATABASE", "data/pfos.sqlite3")


def main() -> None:
    parser = argparse.ArgumentParser(prog="pfos", description="Local-first personal finance ledger")
    parser.add_argument("--database", help="SQLite path (default: PFOS_DATABASE or data/pfos.sqlite3)")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init", help="Initialize the local database")
    account = sub.add_parser("account", help="Manage accounts")
    account_sub = account.add_subparsers(dest="account_command", required=True)
    add = account_sub.add_parser("add")
    add.add_argument("name")
    add.add_argument("--currency", default="INR")
    add.add_argument("--type", default="bank")
    add.add_argument("--institution")
    account_sub.add_parser("list")
    imp = sub.add_parser("import-csv", help="Import a normalized CSV statement")
    imp.add_argument("file")
    imp.add_argument("--account-id", type=int, required=True)
    imp.add_argument("--currency", default="INR")
    imp.add_argument("--sign-convention", choices=["credit-positive"],
                     help="Explicitly interpret unsigned positive amounts as credits")
    tx = sub.add_parser("transactions", help="List recent transactions")
    tx.add_argument("--limit", type=int, default=100)
    args = parser.parse_args()
    database = _database(args)
    if args.command == "init":
        initialize(database)
        result = {"database": str(Path(database)), "initialized": True}
    else:
        initialize(database)
        with connect(database) as db:
            if args.command == "account" and args.account_command == "add":
                result = {"account_id": create_account(db, args.name, args.currency, args.type, args.institution)}
            elif args.command == "account":
                result = list_accounts(db)
            elif args.command == "import-csv":
                result = import_csv(args.file, db, args.account_id, args.currency, args.sign_convention)
            else:
                result = list_transactions(db, args.limit)
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
