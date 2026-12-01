
from server.db import pripoj_db

predmety = [
    "Matematika",
    "Programovanie",
    "Fyzika",
    "Databazy",
    "Anglictina",
    "Operacne systemy",
    "Siete",
    "Signaly"
]

con = pripoj_db()

try:
    con.execute("BEGIN TRANSACTION")

    # Najdeme existujuce skupiny
    skupiny = {
        nazov: id_skupiny
        for id_skupiny, nazov in con.execute(
            "SELECT id, nazov FROM skupiny"
        ).fetchall()
    }

    # Vytvorime chybajuce skupiny
    for predmet in predmety:
        if predmet not in skupiny:
            vysledok = con.execute("""
                INSERT INTO skupiny (nazov, popis)
                VALUES (?, ?)
                RETURNING id
            """, [
                predmet,
                f"Studijna skupina pre predmet {predmet}"
            ]).fetchone()

            skupiny[predmet] = vysledok[0]

    # Vyberieme vygenerovane ulohy
    ulohy = con.execute("""
        SELECT id, popis
        FROM ulohy
        WHERE popis LIKE 'Studijna uloha cislo % z predmetu %'
    """).fetchall()

    presunute = 0

    # Rozdelime ulohy podla predmetu
    for uloha_id, popis in ulohy:
        predmet = popis.split(" z predmetu ", 1)[-1]

        if predmet in skupiny:
            con.execute("""
                UPDATE ulohy
                SET skupina_id = ?
                WHERE id = ?
            """, [skupiny[predmet], uloha_id])

            presunute += 1

    con.execute("COMMIT")

    print(f"Spracovanych uloh: {presunute}")
    print("Ulohy boli rozdelene medzi skupiny.")

    # Kontrola poctov
    vysledky = con.execute("""
        SELECT s.nazov, COUNT(u.id)
        FROM skupiny s
        LEFT JOIN ulohy u ON s.id = u.skupina_id
        GROUP BY s.id, s.nazov
        ORDER BY s.nazov
    """).fetchall()

    for nazov, pocet in vysledky:
        print(f"{nazov}: {pocet} uloh")

except Exception:
    con.execute("ROLLBACK")
    raise

finally:
    con.close()
