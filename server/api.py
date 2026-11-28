import csv
import io

from pydantic import ValidationError

from fastapi import FastAPI, HTTPException, Depends, UploadFile, File
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from server import db, auth
from server.modely import (
    Registracia,
    Prihlasenie,
    NovaSkupina,
    NoveClenstvo,
    NovaUloha,
    UpravaUlohy,
)

app = FastAPI(title="Studijna skupina API")

db.vytvor_tabulky()

bearer = HTTPBearer(auto_error=False)


# Pomocne funkcie

def aktualny_pouzivatel(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer)
):
    if credentials is None:
        raise HTTPException(status_code=401, detail="Nie si prihlaseny")

    pouzivatel_id = auth.ziskaj_pouzivatela_z_tokenu(
        credentials.credentials
    )

    if pouzivatel_id is None:
        raise HTTPException(status_code=401, detail="Neplatny token")

    pouzivatel = db.najdi_pouzivatela_id(pouzivatel_id)

    if pouzivatel is None:
        raise HTTPException(status_code=401, detail="Pouzivatel neexistuje")

    return {
        "id": pouzivatel[0],
        "meno": pouzivatel[1],
        "rola": pouzivatel[2],
        "token": credentials.credentials,
    }


def vyzaduj_admina(pouzivatel=Depends(aktualny_pouzivatel)):
    if pouzivatel["rola"] != "admin":
        raise HTTPException(status_code=403, detail="Nemate opravnenie")
    return pouzivatel


def over_pristup(skupina_id, pouzivatel):
    if pouzivatel["rola"] == "admin":
        return

    if not db.je_clenom(pouzivatel["id"], skupina_id):
        raise HTTPException(status_code=403, detail="Nemate pristup")


def uloha_na_slovnik(u):
    return {
        "id": u[0],
        "skupina_id": u[1],
        "nazov": u[2],
        "popis": u[3],
        "stav": u[4],
    }


def over_skupinu(skupina_id):
    con = db.pripoj_db()
    try:
        riadok = con.execute(
            "SELECT id FROM skupiny WHERE id = ?",
            [skupina_id]
        ).fetchone()
    finally:
        con.close()

    if riadok is None:
        raise HTTPException(status_code=404, detail="Skupina neexistuje")


# Registracia a prihlasenie

@app.post("/registracia", status_code=201)
def registracia(udaje: Registracia):
    if db.najdi_pouzivatela(udaje.meno) is not None:
        raise HTTPException(status_code=409, detail="Meno uz existuje")

    try:
        heslo_hash = auth.zahashuj_heslo(udaje.heslo)
    except ValueError:
        raise HTTPException(status_code=422, detail="Heslo je prilis dlhe")

    try:
        nove_id = db.pridaj_pouzivatela(
            udaje.meno, heslo_hash, "clen"
        )
    except Exception:
        raise HTTPException(status_code=409, detail="Registracia zlyhala")

    return {"id": nove_id, "meno": udaje.meno, "rola": "clen"}


@app.post("/prihlasenie")
def prihlasenie(udaje: Prihlasenie):
    pouzivatel = db.najdi_pouzivatela(udaje.meno)

    if pouzivatel is None:
        raise HTTPException(status_code=401, detail="Nespravne udaje")

    if not auth.over_heslo(udaje.heslo, pouzivatel[2]):
        raise HTTPException(status_code=401, detail="Nespravne udaje")

    token = auth.vytvor_token(pouzivatel[0])

    return {
        "access_token": token,
        "token_type": "bearer",
        "meno": pouzivatel[1],
        "rola": pouzivatel[3],
    }


@app.post("/odhlasenie")
def odhlasenie(pouzivatel=Depends(aktualny_pouzivatel)):
    auth.zmaz_token(pouzivatel["token"])
    return {"sprava": "Uspesne odhlaseny"}


@app.get("/ja")
def moj_profil(pouzivatel=Depends(aktualny_pouzivatel)):
    return {
        "id": pouzivatel["id"],
        "meno": pouzivatel["meno"],
        "rola": pouzivatel["rola"],
    }


# Skupiny

@app.get("/skupiny")
def zoznam_skupin(pouzivatel=Depends(aktualny_pouzivatel)):
    con = db.pripoj_db()
    try:
        if pouzivatel["rola"] == "admin":
            riadky = con.execute(
                "SELECT id, nazov, popis FROM skupiny ORDER BY id"
            ).fetchall()
        else:
            riadky = con.execute("""
                SELECT s.id, s.nazov, s.popis
                FROM skupiny s
                JOIN clenstva c ON s.id = c.skupina_id
                WHERE c.pouzivatel_id = ?
                ORDER BY s.id
            """, [pouzivatel["id"]]).fetchall()
    finally:
        con.close()

    return [
        {"id": r[0], "nazov": r[1], "popis": r[2]}
        for r in riadky
    ]


@app.post("/skupiny", status_code=201)
def nova_skupina(
    udaje: NovaSkupina,
    pouzivatel=Depends(vyzaduj_admina)
):
    nove_id = db.pridaj_skupinu(udaje.nazov, udaje.popis)
    return {"id": nove_id, "nazov": udaje.nazov}


@app.post("/clenstva", status_code=201)
def nove_clenstvo(
    udaje: NoveClenstvo,
    pouzivatel=Depends(vyzaduj_admina)
):
    if db.najdi_pouzivatela_id(udaje.pouzivatel_id) is None:
        raise HTTPException(status_code=404, detail="Pouzivatel neexistuje")

    over_skupinu(udaje.skupina_id)

    if db.je_clenom(udaje.pouzivatel_id, udaje.skupina_id):
        raise HTTPException(status_code=409, detail="Clenstvo uz existuje")

    db.pridaj_clenstvo(udaje.pouzivatel_id, udaje.skupina_id)

    return {"sprava": "Clen bol pridany do skupiny"}


# Ulohy - CRUD

@app.get("/ulohy")
def zoznam_uloh(pouzivatel=Depends(aktualny_pouzivatel)):
    riadky = db.zoznam_uloh(
        pouzivatel["id"],
        pouzivatel["rola"] == "admin"
    )

    return [uloha_na_slovnik(r) for r in riadky]


@app.get("/ulohy/{uloha_id}")
def detail_ulohy(
    uloha_id: int,
    pouzivatel=Depends(aktualny_pouzivatel)
):
    uloha = db.najdi_ulohu(uloha_id)

    if uloha is None:
        raise HTTPException(status_code=404, detail="Uloha neexistuje")

    over_pristup(uloha[1], pouzivatel)

    return uloha_na_slovnik(uloha)


@app.post("/ulohy", status_code=201)
def nova_uloha(
    udaje: NovaUloha,
    pouzivatel=Depends(vyzaduj_admina)
):
    over_skupinu(udaje.skupina_id)

    nove_id = db.pridaj_ulohu(
        udaje.skupina_id,
        udaje.nazov,
        udaje.popis,
        udaje.stav
    )

    return {"id": nove_id, "sprava": "Uloha pridana"}


@app.put("/ulohy/{uloha_id}")
def uprava_ulohy(
    uloha_id: int,
    udaje: UpravaUlohy,
    pouzivatel=Depends(vyzaduj_admina)
):
    if db.najdi_ulohu(uloha_id) is None:
        raise HTTPException(status_code=404, detail="Uloha neexistuje")

    db.uprav_ulohu(
        uloha_id,
        udaje.nazov,
        udaje.popis,
        udaje.stav
    )

    return {"sprava": "Uloha upravena"}


@app.delete("/ulohy/{uloha_id}", status_code=204)
def vymaz_ulohu(
    uloha_id: int,
    pouzivatel=Depends(vyzaduj_admina)
):
    if not db.zmaz_ulohu(uloha_id):
        raise HTTPException(status_code=404, detail="Uloha neexistuje")



# Import uloh z CSV suboru

@app.post("/import/ulohy")
async def import_uloh(
    subor: UploadFile = File(...),
    pouzivatel=Depends(vyzaduj_admina)
):
    if not subor.filename or not subor.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=422,
            detail="Subor musi byt vo formate CSV"
        )

    obsah = await subor.read()

    if len(obsah) > 2_000_000:
        raise HTTPException(
            status_code=422,
            detail="Subor je prilis velky"
        )

    try:
        text = obsah.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise HTTPException(
            status_code=422,
            detail="Subor musi pouzivat UTF-8"
        )

    citac = csv.DictReader(io.StringIO(text), delimiter=";")

    povinne_stlpce = {"skupina_id", "nazov", "popis", "stav"}

    if citac.fieldnames is None or set(citac.fieldnames) != povinne_stlpce:
        raise HTTPException(
            status_code=422,
            detail="CSV musi obsahovat stlpce: skupina_id, nazov, popis, stav"
        )

    pridane = 0
    chyby = []

    for cislo_riadku, riadok in enumerate(citac, start=2):
        try:
            udaje = NovaUloha.model_validate(riadok)

            over_skupinu(udaje.skupina_id)

            db.pridaj_ulohu(
                udaje.skupina_id,
                udaje.nazov,
                udaje.popis,
                udaje.stav
            )

            pridane += 1

        except ValidationError as e:
            chyby.append({
                "riadok": cislo_riadku,
                "dovod": str(e.errors()[0]["msg"])
            })

        except HTTPException as e:
            chyby.append({
                "riadok": cislo_riadku,
                "dovod": e.detail
            })

        except (ValueError, TypeError) as e:
            chyby.append({
                "riadok": cislo_riadku,
                "dovod": str(e)
            })

        except Exception:
            chyby.append({
                "riadok": cislo_riadku,
                "dovod": "Nepodarilo sa ulozit zaznam"
            })

    return {
        "pridane": pridane,
        "pocet_chyb": len(chyby),
        "chyby": chyby
    }
