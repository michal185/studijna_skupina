
from server.db import pripoj_db

con = pripoj_db()

tabulky = con.execute("SHOW TABLES").fetchall()

print("Tabulky v databaze:")

for tabulka in tabulky:
    print(tabulka[0])

con.close()
