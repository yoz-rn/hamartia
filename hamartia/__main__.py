import argparse
import sys

from pathlib import Path
from . import db, debug, export


def main() -> None:
    parser = argparse.ArgumentParser(prog="hamartia")
    parser.add_argument(
    "--db", type=Path, default=db.DB_PATH,
    help="berkas database yang dipakai (bawaan: hamartia.db di folder proyek)",
)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init", help="bangun database kosong dari sql/schema.sql dan sql/seed.sql")
    sub.add_parser("show", help="tampilkan seluruh cerita sebagai pohon teks")
    sub.add_parser("check", help="periksa integritas dan konsistensi data")

    p_export = sub.add_parser("export", help="ekspor seluruh cerita sebagai JSON")
    p_export.add_argument("-o", "--output", type=Path, help="tulis ke berkas, bukan ke layar")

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