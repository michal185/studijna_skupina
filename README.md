
# Študijná skupina

Semestrálny projekt z predmetu Tvorba softvéru v IKT.

## 1. Popis projektu

Študijná skupina je webová aplikácia na správu študijných skupín a úloh.

Aplikácia umožňuje:
- Registráciu a prihlasovanie používateľov.
- Rozdelenie používateľov na administrátorov a členov.
- Zobrazenie študijných skupín.
- Zobrazenie a filtrovanie úloh.
- Pridávanie, úpravu a mazanie úloh.
- Import úloh z CSV súboru.
- Zobrazenie grafov a štatistík.

Administrátor môže spravovať skupiny a úlohy.
Bežný člen môže zobrazovať iba skupiny, do ktorých patrí, a ich úlohy.

## 2. Použité technológie

- Python
- FastAPI – REST API
- Pydantic – validácia údajov
- DuckDB – databáza
- Streamlit – webové rozhranie
- pandas – spracovanie údajov a štatistiky
- bcrypt – bezpečné hashovanie hesiel
- requests – komunikácia Streamlitu s API

## 3. Štruktúra projektu

```text
studijna_skupina/
├── server/
│   ├── api.py
│   ├── db.py
│   ├── modely.py
│   └── auth.py
├── klient/
│   └── app.py
├── data/
│   ├── ulohy.csv
│   └── chybne_ulohy.csv
├── generuj_udaje.py
├── rozdel_ulohy.py
├── priprav_databazu.py
├── vytvor_admina.py
├── kontrola_db.py
├── requirements.txt
├── README.md
└── .gitignore
```

Databázový súbor `studijna_skupina.duckdb` sa vytvára lokálne a nie je uložený na GitHube.

## 4. Inštalácia a spustenie

Na spustenie je potrebný Python a nainštalované knižnice.

### 4.1 Vytvorenie virtuálneho prostredia

V termináli v hlavnom priečinku projektu:

```powershell
py -m venv .venv
```

Aktivácia prostredia vo Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Ak PowerShell blokuje aktiváciu, je možné v aktuálnom termináli zadať:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Potom aktiváciu zopakovať.

### 4.2 Inštalácia knižníc

```powershell
python -m pip install -r requirements.txt
```

### 4.3 Príprava databázy

Pri prvom spustení, keď ešte neexistuje databáza:

```powershell
python priprav_databazu.py --real
```

Program požiada o vytvorenie hesla pre administrátora.

Následne vytvorí:
- Štyri databázové tabuľky.
- Používateľa `admin`.
- Osem študijných skupín.
- 200 ukážkových úloh zo súboru `data/ulohy.csv`.

Tento krok sa vykonáva iba pri prvom spustení novej databázy.

Na otestovanie prípravy bez úpravy existujúcej databázy:

```powershell
python priprav_databazu.py --test
```

### 4.4 Spustenie FastAPI

V prvom termináli:

```powershell
python -m uvicorn server.api:app --reload
```

Dokumentácia API:

http://127.0.0.1:8000/docs

### 4.5 Spustenie Streamlitu

V druhom termináli s aktivovaným virtuálnym prostredím:

```powershell
python -m streamlit run klient/app.py
```

Webová aplikácia:

http://localhost:8501

Oba servery musia byť spustené súčasne.

## 5. Používatelia a oprávnenia

Aplikácia používa dve roly:

**Admin**
- Zobrazuje všetky skupiny a úlohy.
- Vytvára skupiny.
- Pridáva používateľov do skupín cez API.
- Pridáva, upravuje a maže úlohy.
- Importuje CSV súbory.

**Člen**
- Zobrazuje svoje študijné skupiny.
- Zobrazuje úlohy skupín, do ktorých patrí.
- Nemôže pridávať, upravovať ani mazať úlohy.

Heslá sú uložené vo forme bcrypt hashov.

Po prihlásení používateľ dostane token, ktorý sa posiela serveru pri ďalších požiadavkách.

Tokeny sú uložené v pamäti servera. Po jeho reštarte je potrebné opätovné prihlásenie.

Nový používateľ sa môže registrovať v Streamlite. Nový účet má rolu `clen`.

Administrátor môže pridať používateľa do skupiny pomocou endpointu `POST /clenstva` v Swagger UI.

## 6. REST API

API je vytvorené pomocou FastAPI.

| Metóda | Endpoint | Funkcia |
|---|---|---|
| POST | /registracia | Registrácia používateľa |
| POST | /prihlasenie | Prihlásenie používateľa |
| POST | /odhlasenie | Odhlásenie používateľa |
| GET | /ja | Informácie o prihlásenom používateľovi |
| GET | /skupiny | Zoznam dostupných skupín |
| POST | /skupiny | Vytvorenie skupiny |
| POST | /clenstva | Pridanie člena do skupiny |
| GET | /ulohy | Zoznam dostupných úloh |
| GET | /ulohy/{uloha_id} | Detail úlohy |
| POST | /ulohy | Vytvorenie úlohy |
| PUT | /ulohy/{uloha_id} | Úprava úlohy |
| DELETE | /ulohy/{uloha_id} | Zmazanie úlohy |
| POST | /import/ulohy | Import úloh z CSV |

Automatická dokumentácia je dostupná na `/docs`.

API používa chybové odpovede:
- 401 – neprihlásený používateľ alebo neplatný token.
- 403 – používateľ nemá oprávnenie.
- 404 – záznam neexistuje.
- 422 – neplatné vstupné údaje.

## 7. Databáza

Použitá databáza je DuckDB.

Obsahuje štyri tabuľky:

**pouzivatelia**
- id
- meno
- heslo_hash
- rola

**skupiny**
- id
- nazov
- popis

**clenstva**
- pouzivatel_id
- skupina_id

**ulohy**
- id
- skupina_id
- nazov
- popis
- stav

Tabuľka `clenstva` zabezpečuje vzťah mnoho k mnohým medzi používateľmi a skupinami.

### ER diagram

```mermaid
erDiagram
    pouzivatelia ||--o{ clenstva : patri
    skupiny ||--o{ clenstva : obsahuje
    skupiny ||--o{ ulohy : ma

    pouzivatelia {
        int id PK
        varchar meno
        varchar heslo_hash
        varchar rola
    }

    skupiny {
        int id PK
        varchar nazov
        varchar popis
    }

    clenstva {
        int pouzivatel_id PK,FK
        int skupina_id PK,FK
    }

    ulohy {
        int id PK
        int skupina_id FK
        varchar nazov
        varchar popis
        varchar stav
    }
```

## 8. Architektúra aplikácie

Aplikácia je rozdelená na tri hlavné časti:

```mermaid
flowchart TD
    A["Používateľ"] --> B["Streamlit - klient/app.py"]
    B -->|"HTTP požiadavky"| C["FastAPI - server/api.py"]
    C --> D["Pydantic - modely.py"]
    C --> E["Prihlasovanie - auth.py"]
    C --> F["Databázové funkcie - db.py"]
    F --> G[("DuckDB databáza")]
```

Streamlit komunikuje s databázou iba prostredníctvom FastAPI.

FastAPI zabezpečuje validáciu, prihlasovanie, kontrolu oprávnení a databázové operácie.

## 9. Import CSV

Aplikácia podporuje import úloh zo súboru CSV cez FastAPI.

CSV obsahuje stĺpce:

- skupina_id
- nazov
- popis
- stav

Povolené stavy:
- OPEN
- IN PROGRESS
- DONE

Import kontroluje jednotlivé záznamy.

Platné záznamy sa uložia do databázy.
Neplatné záznamy sa odmietnu a API vráti dôvod chyby a číslo riadku.

Test importu:
- 200 platných úloh bolo úspešne importovaných.
- Testovací súbor s chybnými údajmi obsahoval jeden platný a dva neplatné záznamy.
- Oba neplatné záznamy boli odmietnuté.

## 10. Grafy a analytika

Aplikácia obsahuje dva stĺpcové grafy:

**Graf 1 – Úlohy podľa stavu**

Zobrazuje počet úloh so stavmi OPEN, IN PROGRESS a DONE.

**Graf 2 – Úlohy podľa skupiny**

Zobrazuje počet úloh v jednotlivých študijných skupinách.

Štatistiky sú vypočítané pomocou pandas.

### Analytické otázky

Nasledujúce výsledky sú z testovacej databázy s 202 úlohami.

**1. Koľko úloh je dokončených?**

Odpoveď: 71 úloh.

Výsledok sa vypočíta spočítaním úloh, ktorých stav je DONE.

**2. Ktorá skupina má najviac úloh?**

Odpoveď: Databázy – 34 úloh.

Úlohy sa zoskupia podľa študijnej skupiny a vyberie sa skupina s najväčším počtom.

**3. Aké percento úloh je dokončených?**

Odpoveď: 35,15 %.

Výpočet: 71 / 202 * 100.

Výsledky sa automaticky aktualizujú podľa aktuálnych údajov v databáze. Pri čistej inštalácii s 200 úlohami sa môžu mierne líšiť.

## 11. Práca s aplikáciou

Používateľ sa najprv prihlási alebo zaregistruje.

Po prihlásení sú dostupné tieto záložky:

**Skupiny** – zobrazenie dostupných skupín.

**Úlohy** – tabuľka úloh a filtrovanie podľa stavu.

**Správa** – vytváranie skupín a pridávanie, úprava a mazanie úloh. Táto časť je určená administrátorovi.

**Štatistiky** – dva grafy a tri analytické otázky.

### Snímky obrazovky

**Prihlasovanie**

![Prihlasovanie](screenshots/prihlasenie.png)

**Zoznam úloh**

![Zoznam úloh](screenshots/ulohy.png)

**Správa skupín a úloh**

![Správa úloh](screenshots/sprava1.png)

![Ďalšia časť správy](screenshots/sprava2.png)

**Grafy a štatistiky**

![Štatistiky](screenshots/statistiky1.png)

![Grafy](screenshots/statistiky2.png)


## 12. Použitie AI

Pri tvorbe semestrálneho projektu som využíval aj AI. Pomáhala mi hlavne s návrhom databázy, programovaním niektorých častí aplikácie, vytváraním grafov a riešením chýb.

Projekt som postupne pripravoval vo VS Code, spúšťal jednotlivé časti a testoval ich funkčnosť. Skúšal som registráciu, prihlasovanie, prácu s úlohami, import údajov a zobrazovanie štatistík.

Pri práci som sa naučil viac o používaní FastAPI, Streamlitu, databázy DuckDB a o tom, ako tieto časti spolu komunikujú.

## 13. GitHub

Projekt sa vyvíjal vo viacerých etapách.

História Git commitov obsahuje vytvorenie projektu, databázy, API, webového rozhrania a importu údajov.

Repozitár obsahuje zdrojový kód, testovacie CSV údaje a dokumentáciu.
