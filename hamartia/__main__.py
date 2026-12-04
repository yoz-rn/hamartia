import argparse
import sys

from . import db, debug


def main() -> None:
    parser = argparse.ArgumentParser(prog="hamartia")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init", help="bangun database kosong dari sql/schema.sql dan sql/seed.sql")
    sub.add_parser("show", help="tampilkan seluruh cerita sebagai pohon teks")
    sub.add_parser("check", help="periksa integritas dan konsistensi data")
    args = parser.parse_args()

    if args.command == "init":
        db.init_db()
        print(f"Database dibuat: {db.DB_PATH}")
        return

    try:
        con = db.connect()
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
    finally:
        con.close()


if __name__ == "__main__":
    main()