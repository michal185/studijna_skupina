
import secrets

import bcrypt


# Slovnik aktivnych tokenov
tokeny = {}


def zahashuj_heslo(heslo: str) -> str:
    heslo_bytes = heslo.encode("utf-8")

    if len(heslo_bytes) > 72:
        raise ValueError("Heslo je prilis dlhe")

    hash_bytes = bcrypt.hashpw(
        heslo_bytes,
        bcrypt.gensalt()
    )

    return hash_bytes.decode("utf-8")


def over_heslo(heslo: str, heslo_hash: str) -> bool:
    try:
        return bcrypt.checkpw(
            heslo.encode("utf-8"),
            heslo_hash.encode("utf-8")
        )
    except (ValueError, TypeError):
        return False


def vytvor_token(pouzivatel_id: int) -> str:
    token = secrets.token_urlsafe(32)
    tokeny[token] = pouzivatel_id
    return token


def ziskaj_pouzivatela_z_tokenu(token: str):
    return tokeny.get(token)


def zmaz_token(token: str):
    tokeny.pop(token, None)
