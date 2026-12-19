"""Jedno przypomnienie po bezczynności w widocznej karcie, bez odczytu pól."""
from pathlib import Path
import streamlit as st
from app.podpowiedzi import CZAS_BEZCZYNNOSCI, przyjmij_bezczynnosc

_monitor = st.components.v2.component(
    "kierunek.aktywnosc",
    js=Path(__file__).with_suffix('.js').read_text(encoding='utf-8'),
)


def monitoruj_bezczynnosc(identyfikator):
    aktywne = (st.session_state.get("aktywne_podpowiedzi", True)
               and st.session_state.get("przypominaj_o_bezczynnosci", True)
               and identyfikator not in st.session_state.get("przypomnienia_bezczynnosci", []))
    wynik = _monitor(data={"aktywne":aktywne,"sekundy":CZAS_BEZCZYNNOSCI},
                     key=f"aktywnosc_{identyfikator}",height=0,
                     on_bezczynnosc_change=lambda: None)
    if wynik.bezczynnosc:
        przyjmij_bezczynnosc(st.session_state, identyfikator, wynik.bezczynnosc)
