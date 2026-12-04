import argparse

from . import db


def main() -> None:
    parser = argparse.ArgumentParser(prog="hamartia")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init", help="bangun database kosong dari sql/schema.sql dan sql/seed.sql")
    args = parser.parse_args()

    if args.command == "init":
        db.init_db()
        print(f"Database dibuat: {db.DB_PATH}")


if __name__ == "__main__":
    main()