
import requests
import pandas as pd
import streamlit as st

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Studijna skupina",
    page_icon="📚",
    layout="wide"
)


# Komunikacia s FastAPI
def poziadavka(metoda, cesta, **kwargs):
    hlavicky = {}

    if st.session_state.get("token"):
        hlavicky["Authorization"] = f"Bearer {st.session_state.token}"

    try:
        odpoved = requests.request(
            metoda,
            API_URL + cesta,
            headers=hlavicky,
            timeout=10,
            **kwargs
        )

        if odpoved.status_code == 204:
            return True, None

        try:
            data = odpoved.json()
        except ValueError:
            data = {}

        if odpoved.ok:
            return True, data

        if isinstance(data, dict):
            chyba = data.get("detail", "Neznama chyba")
        else:
            chyba = "Neznama chyba"

        return False, str(chyba)

    except requests.RequestException:
        return False, "Nepodarilo sa spojit s FastAPI serverom."


def zobraz_chybu(chyba):
    st.error(str(chyba))


# Ulozenie prihlasenia
if "token" not in st.session_state:
    st.session_state.token = None

if "meno" not in st.session_state:
    st.session_state.meno = None

if "rola" not in st.session_state:
    st.session_state.rola = None


st.title("📚 Studijna skupina")


# Prihlasovanie a registracia
if not st.session_state.token:

    tab1, tab2 = st.tabs(["Prihlasenie", "Registracia"])

    with tab1:
        st.subheader("Prihlasenie")

        with st.form("formular_prihlasenie"):
            meno = st.text_input("Pouzivatelske meno")
            heslo = st.text_input("Heslo", type="password")
            prihlasit = st.form_submit_button("Prihlasit sa")

        if prihlasit:
            uspech, data = poziadavka(
                "POST",
                "/prihlasenie",
                json={"meno": meno, "heslo": heslo}
            )

            if uspech:
                st.session_state.token = data["access_token"]
                st.session_state.meno = data["meno"]
                st.session_state.rola = data["rola"]
                st.rerun()
            else:
                zobraz_chybu(data)

    with tab2:
        st.subheader("Registracia")

        with st.form("formular_registracia"):
            nove_meno = st.text_input("Nove pouzivatelske meno")
            nove_heslo = st.text_input(
                "Nove heslo",
                type="password"
            )
            registrovat = st.form_submit_button("Registrovat sa")

        if registrovat:
            uspech, data = poziadavka(
                "POST",
                "/registracia",
                json={
                    "meno": nove_meno,
                    "heslo": nove_heslo
                }
            )

            if uspech:
                st.success("Registracia bola uspesna. Teraz sa prihlas.")
            else:
                zobraz_chybu(data)

    st.stop()


# Kontrola aktualneho prihlasenia
uspech, profil = poziadavka("GET", "/ja")

if not uspech:
    zobraz_chybu(profil)
    st.session_state.token = None
    st.session_state.meno = None
    st.session_state.rola = None

    if st.button("Spat na prihlasenie"):
        st.rerun()

    st.stop()


# Bocny panel
with st.sidebar:
    st.header("Pouzivatel")

    st.write("Meno:", st.session_state.meno)
    st.write("Rola:", st.session_state.rola)

    if st.button("Odhlasit sa"):
        uspech, data = poziadavka("POST", "/odhlasenie")

        if uspech:
            st.session_state.token = None
            st.session_state.meno = None
            st.session_state.rola = None
            st.rerun()
        else:
            zobraz_chybu(data)


# Nacitanie dat
uspech_skupiny, skupiny = poziadavka("GET", "/skupiny")
uspech_ulohy, ulohy = poziadavka("GET", "/ulohy")

if not uspech_skupiny:
    zobraz_chybu(skupiny)
    st.stop()

if not uspech_ulohy:
    zobraz_chybu(ulohy)
    st.stop()


# Hlavne zalozky
tab_skupiny, tab_ulohy, tab_sprava = st.tabs([
    "Skupiny",
    "Ulohy",
    "Sprava"
])


# Zobrazenie skupin
with tab_skupiny:
    st.subheader("Moje studijne skupiny")

    if skupiny:
        df_skupiny = pd.DataFrame(skupiny)

        st.dataframe(
            df_skupiny,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Zatial nemas ziadne studijne skupiny.")


# Zobrazenie a filtrovanie uloh
with tab_ulohy:
    st.subheader("Zoznam uloh")

    if ulohy:
        df = pd.DataFrame(ulohy)

        filter_stav = st.selectbox(
            "Filtrovat podla stavu",
            ["Vsetky", "OPEN", "IN PROGRESS", "DONE"]
        )

        if filter_stav != "Vsetky":
            df = df[df["stav"] == filter_stav]

        st.write(f"Pocet zobrazenych uloh: {len(df)}")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Zatial nemas ziadne ulohy.")


# Sprava dat
with tab_sprava:
    st.subheader("Sprava skupin a uloh")

    if st.session_state.rola != "admin":
        st.info("Tato cast je dostupna iba administratorovi.")

    else:
        st.markdown("### Pridanie skupiny")

        with st.form("pridanie_skupiny"):
            nazov_skupiny = st.text_input("Nazov skupiny")
            popis_skupiny = st.text_input("Popis skupiny")
            vytvor_skupinu = st.form_submit_button("Pridat skupinu")

        if vytvor_skupinu:
            uspech, data = poziadavka(
                "POST",
                "/skupiny",
                json={
                    "nazov": nazov_skupiny,
                    "popis": popis_skupiny
                }
            )

            if uspech:
                st.success("Skupina bola pridana.")
                st.rerun()
            else:
                zobraz_chybu(data)

        st.divider()
        st.markdown("### Pridanie ulohy")

        if skupiny:
            moznosti_skupin = {
                f"{s['nazov']} (ID {s['id']})": s["id"]
                for s in skupiny
            }

            with st.form("pridanie_ulohy"):
                vybrana_skupina = st.selectbox(
                    "Skupina",
                    list(moznosti_skupin.keys())
                )

                nazov = st.text_input("Nazov ulohy")
                popis = st.text_area("Popis ulohy")

                stav = st.selectbox(
                    "Stav ulohy",
                    ["OPEN", "IN PROGRESS", "DONE"]
                )

                pridat = st.form_submit_button("Pridat ulohu")

            if pridat:
                uspech, data = poziadavka(
                    "POST",
                    "/ulohy",
                    json={
                        "skupina_id": moznosti_skupin[vybrana_skupina],
                        "nazov": nazov,
                        "popis": popis,
                        "stav": stav
                    }
                )

                if uspech:
                    st.success("Uloha bola pridana.")
                    st.rerun()
                else:
                    zobraz_chybu(data)

        else:
            st.info("Najprv vytvor studijnu skupinu.")

        st.divider()
        st.markdown("### Uprava ulohy")

        if ulohy:
            moznosti_uloh = {
                f"{u['nazov']} (ID {u['id']})": u
                for u in ulohy
            }

            vybrana_uloha = st.selectbox(
                "Vyber ulohu na upravu",
                list(moznosti_uloh.keys())
            )

            povodna_uloha = moznosti_uloh[vybrana_uloha]

            with st.form(f"uprava_{povodna_uloha['id']}"):
                upraveny_nazov = st.text_input(
                    "Novy nazov",
                    value=povodna_uloha["nazov"]
                )

                upraveny_popis = st.text_area(
                    "Novy popis",
                    value=povodna_uloha["popis"] or ""
                )

                stavy = ["OPEN", "IN PROGRESS", "DONE"]

                upraveny_stav = st.selectbox(
                    "Novy stav",
                    stavy,
                    index=stavy.index(povodna_uloha["stav"])
                )

                ulozit = st.form_submit_button("Ulozit zmeny")

            if ulozit:
                uspech, data = poziadavka(
                    "PUT",
                    f"/ulohy/{povodna_uloha['id']}",
                    json={
                        "nazov": upraveny_nazov,
                        "popis": upraveny_popis,
                        "stav": upraveny_stav
                    }
                )

                if uspech:
                    st.success("Uloha bola upravena.")
                    st.rerun()
                else:
                    zobraz_chybu(data)

            st.divider()
            st.markdown("### Zmazanie ulohy")

            smazat_uloha = st.selectbox(
                "Vyber ulohu na zmazanie",
                list(moznosti_uloh.keys())
            )

            potvrdit = st.checkbox("Potvrdzujem zmazanie ulohy")

            if st.button(
                "Zmazat ulohu",
                disabled=not potvrdit
            ):
                id_ulohy = moznosti_uloh[smazat_uloha]["id"]

                uspech, data = poziadavka(
                    "DELETE",
                    f"/ulohy/{id_ulohy}"
                )

                if uspech:
                    st.success("Uloha bola zmazana.")
                    st.rerun()
                else:
                    zobraz_chybu(data)

        else:
            st.info("Zatial nie su vytvorene ziadne ulohy.")
