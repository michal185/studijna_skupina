
import csv
import random
from pathlib import Path

random.seed(42)

# Priecinok na vstupne udaje
priecinok = Path(__file__).resolve().parent / "data"
priecinok.mkdir(exist_ok=True)

subor = priecinok / "ulohy.csv"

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

cinnosti = [
    "Vypocitat priklady",
    "Naucit sa teoriu",
    "Vypracovat zadanie",
    "Pripravit prezentaciu",
    "Dokoncit projekt",
    "Zopakovat ucivo",
    "Pripravit sa na test",
    "Skontrolovat riesenie"
]

stavy = ["OPEN", "IN PROGRESS", "DONE"]

with open(subor, "w", newline="", encoding="utf-8") as f:
    zapisovac = csv.writer(f, delimiter=";")

    zapisovac.writerow([
        "skupina_id",
        "nazov",
        "popis",
        "stav"
    ])

    for i in range(1, 201):
        predmet = random.choice(predmety)
        cinnost = random.choice(cinnosti)
        stav = random.choice(stavy)

        zapisovac.writerow([
            1,
            f"{cinnost} - {predmet} {i}",
            f"Studijna uloha cislo {i} z predmetu {predmet}",
            stav
        ])

print(f"CSV subor bol vytvoreny: {subor}")
print("Pocet uloh: 200")
