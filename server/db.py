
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



# Funkcie na pracu s pouzivatelmi

def pridaj_pouzivatela(meno, heslo_hash, rola="clen"):
    con = pripoj_db()
    try:
        vysledok = con.execute("""
            INSERT INTO pouzivatelia (meno, heslo_hash, rola)
            VALUES (?, ?, ?)
            RETURNING id
        """, [meno, heslo_hash, rola]).fetchone()

        return vysledok[0]
    finally:
        con.close()


def najdi_pouzivatela(meno):
    con = pripoj_db()
    try:
        return con.execute("""
            SELECT id, meno, heslo_hash, rola
            FROM pouzivatelia
            WHERE meno = ?
        """, [meno]).fetchone()
    finally:
        con.close()


def najdi_pouzivatela_id(pouzivatel_id):
    con = pripoj_db()
    try:
        return con.execute("""
            SELECT id, meno, rola
            FROM pouzivatelia
            WHERE id = ?
        """, [pouzivatel_id]).fetchone()
    finally:
        con.close()


# Funkcie na pracu so skupinami

def pridaj_skupinu(nazov, popis):
    con = pripoj_db()
    try:
        vysledok = con.execute("""
            INSERT INTO skupiny (nazov, popis)
            VALUES (?, ?)
            RETURNING id
        """, [nazov, popis]).fetchone()

        return vysledok[0]
    finally:
        con.close()


def pridaj_clenstvo(pouzivatel_id, skupina_id):
    con = pripoj_db()
    try:
        con.execute("""
            INSERT INTO clenstva (pouzivatel_id, skupina_id)
            VALUES (?, ?)
        """, [pouzivatel_id, skupina_id])
    finally:
        con.close()


def je_clenom(pouzivatel_id, skupina_id):
    con = pripoj_db()
    try:
        vysledok = con.execute("""
            SELECT 1 FROM clenstva
            WHERE pouzivatel_id = ? AND skupina_id = ?
        """, [pouzivatel_id, skupina_id]).fetchone()

        return vysledok is not None
    finally:
        con.close()


# Funkcie na pracu s ulohami

def pridaj_ulohu(skupina_id, nazov, popis, stav):
    con = pripoj_db()
    try:
        vysledok = con.execute("""
            INSERT INTO ulohy (skupina_id, nazov, popis, stav)
            VALUES (?, ?, ?, ?)
            RETURNING id
        """, [skupina_id, nazov, popis, stav]).fetchone()

        return vysledok[0]
    finally:
        con.close()


def najdi_ulohu(uloha_id):
    con = pripoj_db()
    try:
        return con.execute("""
            SELECT id, skupina_id, nazov, popis, stav
            FROM ulohy
            WHERE id = ?
        """, [uloha_id]).fetchone()
    finally:
        con.close()


def zoznam_uloh(pouzivatel_id, je_admin=False):
    con = pripoj_db()
    try:
        if je_admin:
            return con.execute("""
                SELECT id, skupina_id, nazov, popis, stav
                FROM ulohy
                ORDER BY id
            """).fetchall()

        return con.execute("""
            SELECT u.id, u.skupina_id, u.nazov, u.popis, u.stav
            FROM ulohy u
            JOIN clenstva c ON u.skupina_id = c.skupina_id
            WHERE c.pouzivatel_id = ?
            ORDER BY u.id
        """, [pouzivatel_id]).fetchall()
    finally:
        con.close()


def uprav_ulohu(uloha_id, nazov, popis, stav):
    con = pripoj_db()
    try:
        vysledok = con.execute("""
            UPDATE ulohy
            SET nazov = ?, popis = ?, stav = ?
            WHERE id = ?
            RETURNING id
        """, [nazov, popis, stav, uloha_id]).fetchone()

        return vysledok is not None
    finally:
        con.close()


def zmaz_ulohu(uloha_id):
    con = pripoj_db()
    try:
        vysledok = con.execute("""
            DELETE FROM ulohy
            WHERE id = ?
            RETURNING id
        """, [uloha_id]).fetchone()

        return vysledok is not None
    finally:
        con.close()
