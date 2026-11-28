
import getpass

from server import db, auth

meno = input("Meno admina: ").strip()

if len(meno) < 3:
    print("Meno musi mat aspon 3 znaky.")
elif db.najdi_pouzivatela(meno) is not None:
    print("Pouzivatel uz existuje.")
else:
    heslo = getpass.getpass("Heslo admina: ")

    if len(heslo) < 6 or len(heslo.encode("utf-8")) > 72:
        print("Heslo musi mat aspon 6 znakov a najviac 72 bajtov.")
    else:
        heslo_hash = auth.zahashuj_heslo(heslo)
        nove_id = db.pridaj_pouzivatela(meno, heslo_hash, "admin")
        print(f"Admin bol vytvoreny. ID: {nove_id}")
