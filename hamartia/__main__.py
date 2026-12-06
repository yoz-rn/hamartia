import argparse
import sys

from pathlib import Path
from . import db, debug, export


def main() -> None:
    parser = argparse.ArgumentParser(prog="hamartia")
    parser.add_argument(
    "--db", type=Path, default=db.DB_PATH,
    help="the database file (default: hamartia.db in root)",
)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init", help="inititate an empty database complete with schema and seed")
    sub.add_parser("show", help="view a complete story in tree-formatted text")
    sub.add_parser("check", help="check data integrity and consistency")

    p_export = sub.add_parser("export", help="export story in JSON")
    p_export.add_argument("-o", "--output", type=Path, help="write to file instead of screen")

    args = parser.parse_args()

    if args.command == "init":
        db.init_db(args.db)
        print(f"Database dibuat: {args.db}")
        return

    try:
        con = db.connect(args.db)
    except FileNotFoundError as e:
        sys.exit(str(e))

    try:
        if args.command == "show":
            print(debug.render_story(con))
        elif args.command == "check":
            all_ok = True
            for name, problems in debug.run_checks(con):
                if problems:
                    all_ok = False
                    print(f"[GAGAL] {name}")
                    for p in problems:
                        print(f"        - {p}")
                else:
                    print(f"[ OK ]  {name}")
            sys.exit(0 if all_ok else 1)
        elif args.command == "export":
            text = export.dumps(export.build_export(con))
            if args.output:
                args.output.parent.mkdir(parents=True, exist_ok=True)
                args.output.write_text(text + "\n", encoding="utf-8")
                print(f"Diekspor ke {args.output}")
            else:
                print(text)
    finally:
        con.close()


if __name__ == "__main__":
    main()