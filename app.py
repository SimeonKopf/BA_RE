"""Counterfactual-Probing-System — Streamlit Chat-Interface (Modus 1).

Startbereit mit: streamlit run app.py
Kein Login noetig. API-Key ueber .env-Datei.

Erfuellt AF5 (lauffaehiges Chat-Interface).
"""

import streamlit as st

from src.utils.config_loader import load_config
from src.utils.llm_client import LLMClient
from src.agents.interview_agent import InterviewAgent


def init_session_state():
    if "config" not in st.session_state:
        st.session_state.config = load_config()

    if "agent" not in st.session_state:
        config = st.session_state.config
        llm_client = LLMClient(
            model=config["cpm"]["model"],
            temperature=config["cpm"]["temperature"],
            top_p=config["cpm"]["top_p"],
            max_tokens=config["cpm"]["max_tokens"],
            seed=config["cpm"]["seed"],
        )
        st.session_state.agent = InterviewAgent(llm_client)

    if "messages" not in st.session_state:
        opening = st.session_state.agent.get_opening_question()
        st.session_state.messages = [
            {"role": "assistant", "content": opening}
        ]
        st.session_state.debug_info = []


def main():
    st.set_page_config(
        page_title="CPS — Counterfactual-Probing Interview",
        page_icon="🎯",
        layout="centered",
    )

    st.title("Requirements-Interview")
    st.caption(
        "Counterfactual-Probing-System (CPS) — "
        "Interaktiver Modus fuer Requirements Elicitation"
    )

    init_session_state()

    # Sidebar: Steuerung
    with st.sidebar:
        st.header("Steuerung")

        if st.button("Interview neu starten", use_container_width=True):
            st.session_state.agent.reset()
            opening = st.session_state.agent.get_opening_question()
            st.session_state.messages = [
                {"role": "assistant", "content": opening}
            ]
            st.session_state.debug_info = []
            st.rerun()

        debug_mode = st.toggle("Debug-Modus", value=False)

        st.divider()
        st.header("Konfiguration")
        config = st.session_state.config
        st.text(f"Modell: {config['cpm']['model']}")
        st.text(f"Temperatur: {config['cpm']['temperature']}")
        st.text(f"Seed: {config['cpm']['seed']}")

        st.divider()
        turn_count = st.session_state.agent.memory.turn_count
        max_turns = config["interview"]["max_turns"]
        st.metric("Turns", f"{turn_count // 2} / {max_turns}")

    # Chat-Verlauf anzeigen
    for i, msg in enumerate(st.session_state.messages):
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

            # Debug-Info anzeigen
            if debug_mode and i < len(st.session_state.debug_info):
                info = st.session_state.debug_info[i]
                if info:
                    with st.expander("Debug-Info"):
                        st.json(info)

    # Eingabefeld
    max_turns = st.session_state.config["interview"]["max_turns"]
    current_turns = st.session_state.agent.memory.turn_count // 2

    if current_turns >= max_turns:
        st.info(
            f"Das Interview hat die maximale Anzahl von {max_turns} Turns erreicht. "
            "Bitte starten Sie ein neues Interview ueber die Seitenleiste."
        )
        return

    if user_input := st.chat_input("Ihre Antwort..."):
        # Nutzer-Nachricht anzeigen
        st.session_state.messages.append({"role": "user", "content": user_input})
        st.session_state.debug_info.append(None)

        with st.chat_message("user"):
            st.write(user_input)

        # Interview-Agent verarbeitet Aussage
        with st.spinner("Naechste Frage wird generiert..."):
            result = st.session_state.agent.process_statement(user_input)

        # Antwort anzeigen
        st.session_state.messages.append(
            {"role": "assistant", "content": result.question}
        )

        debug_data = {
            "is_counterfactual": result.is_counterfactual,
            "filter_result": result.filter_result.to_dict() if result.filter_result else None,
        }
        st.session_state.debug_info.append(debug_data)

        with st.chat_message("assistant"):
            st.write(result.question)

            if debug_mode:
                with st.expander("Debug-Info"):
                    st.json(debug_data)

        st.rerun()


if __name__ == "__main__":
    import sys
    from streamlit.web import cli as stcli

    sys.argv = ["streamlit", "run", __file__]
    stcli.main()
