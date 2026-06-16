from datetime import datetime

import streamlit as st

from services.animations import add_animated_divider, inject_custom_css

from services.history_service import save_session
from timers.pomodoro import create_pomodoro_timer
from timers.timer_manager import TimerPhase, TimerStatus
from timers.ultradian import create_ultradian_timer

st.set_page_config(
    page_title="Foco | StudentFlow",
    page_icon="🎯",
    layout="centered",
)

# Injetar animações
inject_custom_css()

st.title("🎯 Modo Foco")
st.caption("Escolha uma técnica e mantenha o ritmo de estudo.")
add_animated_divider()


TECHNIQUES = {
    "Pomodoro (25/5)": create_pomodoro_timer,
    "Ultradiano (90/20)": create_ultradian_timer,
}

if "selected_technique" not in st.session_state:
    st.session_state.selected_technique = "Pomodoro (25/5)"

selected = st.selectbox(
    "Técnica de foco",
    options=list(TECHNIQUES.keys()),
    key="technique_select",
)

if selected != st.session_state.selected_technique:
    st.session_state.selected_technique = selected
    st.session_state.pop("studentflow_timer", None)


timer = TECHNIQUES[selected]()
state = timer.sync(st.session_state)
remaining = timer.remaining_seconds(st.session_state)
status = TimerStatus(state["status"])


def _phase_duration_minutes(phase: TimerPhase) -> int:
    return timer._phase_seconds(phase) // 60


def _persist_completed_session(current_state: dict) -> None:
    completed_at_raw = current_state.get("completed_at")
    if not completed_at_raw:
        return

    save_key = f"{current_state['phase']}_{completed_at_raw}"
    if st.session_state.get("history_saved_key") == save_key:
        return

    phase = TimerPhase(current_state["phase"])
    save_session(
        technique=timer.config.name,
        phase=phase.value,
        duration_minutes=_phase_duration_minutes(phase),
        cycle_number=int(current_state["cycle_count"]),
        completed_at=datetime.fromisoformat(completed_at_raw),
    )
    st.session_state["history_saved_key"] = save_key


if status == TimerStatus.COMPLETED:
    _persist_completed_session(state)

col_info, col_cycle = st.columns(2)
with col_info:
    st.metric("Fase", timer.phase_label(st.session_state))
with col_cycle:
    st.metric("Ciclos concluídos", int(state["cycle_count"]))

st.markdown(f"## {timer.format_time(remaining)}")

if status == TimerStatus.COMPLETED:
    st.success(
        f"{timer.phase_label(st.session_state)} concluído! Hora de avançar."
    )
elif status == TimerStatus.RUNNING:
    st.info("Timer em andamento.")
elif status == TimerStatus.PAUSED:
    st.warning("Timer pausado.")
else:
    st.write("Pronto para começar.")

controls = st.columns(4)

with controls[0]:
    if st.button(
        "Iniciar",
        use_container_width=True,
        disabled=status == TimerStatus.RUNNING,
    ):
        timer.start(st.session_state)
        st.rerun()

with controls[1]:
    if st.button(
        "Pausar",
        use_container_width=True,
        disabled=status != TimerStatus.RUNNING,
    ):
        timer.pause(st.session_state)
        st.rerun()

with controls[2]:
    if st.button("Pular fase", use_container_width=True):
        timer.skip_phase(st.session_state)
        st.rerun()

with controls[3]:
    if st.button("Reiniciar", use_container_width=True):
        timer.reset(st.session_state)
        st.rerun()

if status == TimerStatus.COMPLETED:
    if st.button(
        "Próxima fase",
        type="primary",
        use_container_width=True,
    ):
        timer.complete_and_continue(st.session_state)
        st.rerun()

if status == TimerStatus.RUNNING:
    phase = TimerPhase(state["phase"])
    total_seconds = timer._phase_seconds(phase)
    elapsed = max(total_seconds - remaining, 0)
    st.progress(min(elapsed / total_seconds, 1.0) if total_seconds else 0.0)

    # Evita time.sleep: o Streamlit atualiza em reruns.
    # Rerun apenas quando passar 1 segundo inteiro.
    if "last_tick" not in st.session_state:
        st.session_state.last_tick = 0

    now = int(datetime.now().timestamp())
    if now != st.session_state.last_tick:
        st.session_state.last_tick = now
        st.rerun()

