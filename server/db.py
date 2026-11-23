
from pathlib import Path
import duckdb

# Cesta k databaze
CESTA_DB = Path(__file__).resolve().parent.parent / "data" / "studijna_skupina.duckdb"


def pripoj_db():
    # Vytvori priecinok data, ak neexistuje
    CESTA_DB.parent.mkdir(parents=True, exist_ok=True)

    # Pripojenie k databaze
    return duckdb.connect(str(CESTA_DB))


def vytvor_tabulky():
    con = pripoj_db()

    try:
        # Sekvencie na vytvaranie ID
        con.execute("CREATE SEQUENCE IF NOT EXISTS seq_pouzivatelia START 1")
        con.execute("CREATE SEQUENCE IF NOT EXISTS seq_skupiny START 1")
        con.execute("CREATE SEQUENCE IF NOT EXISTS seq_ulohy START 1")

        # 1. Tabulka pouzivatelov
        con.execute("""
            CREATE TABLE IF NOT EXISTS pouzivatelia (
                id INTEGER PRIMARY KEY DEFAULT nextval('seq_pouzivatelia'),
                meno VARCHAR NOT NULL UNIQUE,
                heslo_hash VARCHAR NOT NULL,
                rola VARCHAR NOT NULL DEFAULT 'clen',
                CHECK (rola IN ('admin', 'clen'))
            )
        """)

        # 2. Tabulka skupin
        con.execute("""
            CREATE TABLE IF NOT EXISTS skupiny (
                id INTEGER PRIMARY KEY DEFAULT nextval('seq_skupiny'),
                nazov VARCHAR NOT NULL,
                popis VARCHAR
            )
        """)

        # 3. Prepojenie pouzivatelov a skupin
        con.execute("""
            CREATE TABLE IF NOT EXISTS clenstva (
                pouzivatel_id INTEGER NOT NULL,
                skupina_id INTEGER NOT NULL,
                PRIMARY KEY (pouzivatel_id, skupina_id),
                FOREIGN KEY (pouzivatel_id) REFERENCES pouzivatelia(id),
                FOREIGN KEY (skupina_id) REFERENCES skupiny(id)
            )
        """)

        # 4. Tabulka uloh
        con.execute("""
            CREATE TABLE IF NOT EXISTS ulohy (
                id INTEGER PRIMARY KEY DEFAULT nextval('seq_ulohy'),
                skupina_id INTEGER NOT NULL,
                nazov VARCHAR NOT NULL,
                popis VARCHAR,
                stav VARCHAR NOT NULL DEFAULT 'OPEN',
                FOREIGN KEY (skupina_id) REFERENCES skupiny(id),
                CHECK (stav IN ('OPEN', 'IN PROGRESS', 'DONE'))
            )
        """)

        print("Tabulky boli uspesne vytvorene.")

    finally:
        con.close()


if __name__ == "__main__":
    vytvor_tabulky()
