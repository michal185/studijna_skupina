
from typing import Literal

from pydantic import BaseModel, Field


# Udaje pri registracii
class Registracia(BaseModel):
    meno: str = Field(min_length=3, max_length=50)
    heslo: str = Field(min_length=6, max_length=72)


# Udaje pri prihlasovani
class Prihlasenie(BaseModel):
    meno: str
    heslo: str


# Vytvorenie skupiny
class NovaSkupina(BaseModel):
    nazov: str = Field(min_length=1, max_length=100)
    popis: str = ""


# Pridanie pouzivatela do skupiny
class NoveClenstvo(BaseModel):
    pouzivatel_id: int = Field(gt=0)
    skupina_id: int = Field(gt=0)


# Vytvorenie ulohy
class NovaUloha(BaseModel):
    skupina_id: int = Field(gt=0)
    nazov: str = Field(min_length=1, max_length=100)
    popis: str = ""
    stav: Literal["OPEN", "IN PROGRESS", "DONE"] = "OPEN"


# Uprava ulohy
class UpravaUlohy(BaseModel):
    nazov: str = Field(min_length=1, max_length=100)
    popis: str = ""
    stav: Literal["OPEN", "IN PROGRESS", "DONE"]
