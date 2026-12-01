
import argparse
import csv
import getpass
import secrets
import tempfile
from pathlib import Path

from server import auth, db
from server.modely import NovaUloha


PRIECINOK = Path(__file__).resolve().parent
CSV_SUBOR = PRIECINOK / "data" / "ulohy.csv"

PREDMETY = [
    "Matematika",
    "Programovanie",
    "Fyzika",
    "Databazy",
    "Anglictina",
    "Operacne systemy",
    "Siete",
    "Signaly",
]


def priprav(admin_heslo):
    db.vytvor_tabulky()

    heslo_hash = auth.zahashuj_heslo(admin_heslo)
    db.pridaj_pouzivatela("admin", heslo_hash, "admin")

    skupiny = {}

    for predmet in PREDMETY:
        skupiny[predmet] = db.pridaj_skupinu(
            predmet,
            f"Studijna skupina pre predmet {predmet}"
        )

    pocet = 0

    with open(CSV_SUBOR, newline="", encoding="utf-8-sig") as f:
        citac = csv.DictReader(f, delimiter=";")

        if set(citac.fieldnames or []) != {
            "skupina_id", "nazov", "popis", "stav"
        }:
            raise ValueError("CSV nema spravne stlpce.")

        for riadok in citac:
            udaje = NovaUloha.model_validate(riadok)

            if " z predmetu " not in udaje.popis:
                raise ValueError("V ulohe chyba nazov predmetu.")

            predmet = udaje.popis.split(" z predmetu ", 1)[1]

            if predmet not in skupiny:
                raise ValueError(f"Neznama skupina: {predmet}")

            db.pridaj_ulohu(
                skupiny[predmet],
                udaje.nazov,
                udaje.popis,
                udaje.stav
            )

            pocet += 1

    print(f"Vytvorenych skupin: {len(skupiny)}")
    print(f"Importovanych uloh: {pocet}")

    con = db.pripoj_db()
    try:
        vysledok = con.execute("""
            SELECT COUNT(*) FROM ulohy
        """).fetchone()[0]
        print(f"Pocet uloh v databaze: {vysledok}")
    finally:
        con.close()

    print("Databaza je pripravena.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--test",
        action="store_true",
        help="Vyskusanie na docasnej databaze"
    )
    parser.add_argument(
        "--real",
        action="store_true",
        help="Vytvorenie skutocnej databazy"
    )

    args = parser.parse_args()

    if args.test == args.real:
        parser.error("Zadaj bud --test alebo --real.")

    if not CSV_SUBOR.is_file():
        raise SystemExit("Chyba subor data/ulohy.csv")

    if args.test:
        with tempfile.TemporaryDirectory() as adresar:
            db.CESTA_DB = (
                Path(adresar) / "test_studijna_skupina.duckdb"
            )
            print("Spustam test na docasnej databaze.")
            priprav(secrets.token_urlsafe(24))

        print("Test ukonceny. Povodna databaza sa nemenila.")

    else:
        if db.CESTA_DB.exists():
            raise SystemExit(
                "Databaza uz existuje. Nebudem ju prepisovat."
            )

        heslo = getpass.getpass("Zadaj heslo admina: ")

        if not 6 <= len(heslo.encode("utf-8")) <= 72:
            raise SystemExit(
                "Heslo musi mat 6 az 72 bajtov."
            )

        priprav(heslo)


if __name__ == "__main__":
    main()
