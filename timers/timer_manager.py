from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum


class TimerPhase(Enum):
    WORK = "work"
    BREAK = "break"
    LONG_BREAK = "long_break"


class TimerStatus(Enum):
    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"


@dataclass(frozen=True)
class TimerConfig:
    name: str
    work_minutes: int
    break_minutes: int
    long_break_minutes: int | None = None
    cycles_before_long_break: int | None = None


class TimerManager:
    """Gerencia o estado de um timer de foco baseado em session state."""

    SESSION_KEY = "studentflow_timer"

    def __init__(self, config: TimerConfig):
        self.config = config

    def _now(self) -> datetime:
        return datetime.now()

    def _phase_seconds(self, phase: TimerPhase) -> int:
        if phase == TimerPhase.WORK:
            return self.config.work_minutes * 60
        if phase == TimerPhase.LONG_BREAK:
            minutes = self.config.long_break_minutes or self.config.break_minutes
            return minutes * 60
        return self.config.break_minutes * 60

    def _default_state(self) -> dict:
        return {
            "config_name": self.config.name,
            "status": TimerStatus.IDLE.value,
            "phase": TimerPhase.WORK.value,
            "cycle_count": 0,
            "end_at": None,
            "remaining_seconds": self._phase_seconds(TimerPhase.WORK),
            "paused_remaining_seconds": None,
        }

    def get_state(self, session_state) -> dict:
        state = session_state.get(self.SESSION_KEY)
        if state is None or state.get("config_name") != self.config.name:
            state = self._default_state()
            session_state[self.SESSION_KEY] = state
        return state

    def _save(self, session_state, state: dict) -> None:
        session_state[self.SESSION_KEY] = state

    def remaining_seconds(self, session_state) -> int:
        state = self.get_state(session_state)
        status = TimerStatus(state["status"])

        if status == TimerStatus.IDLE:
            return self._phase_seconds(TimerPhase(state["phase"]))
        if status == TimerStatus.PAUSED:
            return int(state["paused_remaining_seconds"])
        if status == TimerStatus.COMPLETED:
            return 0

        end_at = datetime.fromisoformat(state["end_at"])
        remaining = int((end_at - self._now()).total_seconds())
        return max(remaining, 0)

    def sync(self, session_state) -> dict:
        state = self.get_state(session_state)
        status = TimerStatus(state["status"])

        if status != TimerStatus.RUNNING:
            return state

        remaining = self.remaining_seconds(session_state)
        if remaining > 0:
            state["remaining_seconds"] = remaining
            self._save(session_state, state)
            return state

        state["status"] = TimerStatus.COMPLETED.value
        state["remaining_seconds"] = 0
        state["completed_at"] = self._now().isoformat()
        self._save(session_state, state)
        return state

    def start(self, session_state) -> None:
        state = self.get_state(session_state)
        phase = TimerPhase(state["phase"])
        seconds = self.remaining_seconds(session_state) or self._phase_seconds(phase)

        state.update(
            {
                "status": TimerStatus.RUNNING.value,
                "end_at": (self._now() + timedelta(seconds=seconds)).isoformat(),
                "remaining_seconds": seconds,
                "paused_remaining_seconds": None,
            }
        )
        self._save(session_state, state)

    def pause(self, session_state) -> None:
        state = self.sync(session_state)
        if TimerStatus(state["status"]) != TimerStatus.RUNNING:
            return

        remaining = self.remaining_seconds(session_state)
        state.update(
            {
                "status": TimerStatus.PAUSED.value,
                "paused_remaining_seconds": remaining,
                "end_at": None,
                "remaining_seconds": remaining,
            }
        )
        self._save(session_state, state)

    def reset(self, session_state) -> None:
        self._save(session_state, self._default_state())

    def skip_phase(self, session_state) -> None:
        state = self.get_state(session_state)
        self._advance_phase(state)
        state["status"] = TimerStatus.IDLE.value
        state["end_at"] = None
        state["paused_remaining_seconds"] = None
        state["remaining_seconds"] = self._phase_seconds(TimerPhase(state["phase"]))
        self._save(session_state, state)

    def complete_and_continue(self, session_state) -> None:
        state = self.get_state(session_state)
        self._advance_phase(state)
        state["status"] = TimerStatus.IDLE.value
        state["end_at"] = None
        state["paused_remaining_seconds"] = None
        state["remaining_seconds"] = self._phase_seconds(TimerPhase(state["phase"]))
        self._save(session_state, state)

    def _advance_phase(self, state: dict) -> None:
        current_phase = TimerPhase(state["phase"])

        if current_phase == TimerPhase.WORK:
            state["cycle_count"] = int(state["cycle_count"]) + 1
            if (
                self.config.cycles_before_long_break
                and self.config.long_break_minutes
                and state["cycle_count"] % self.config.cycles_before_long_break == 0
            ):
                state["phase"] = TimerPhase.LONG_BREAK.value
            else:
                state["phase"] = TimerPhase.BREAK.value
        else:
            state["phase"] = TimerPhase.WORK.value

    def phase_label(self, session_state) -> str:
        phase = TimerPhase(self.get_state(session_state)["phase"])
        labels = {
            TimerPhase.WORK: "Foco",
            TimerPhase.BREAK: "Pausa",
            TimerPhase.LONG_BREAK: "Pausa longa",
        }
        return labels[phase]

    def format_time(self, total_seconds: int) -> str:
        minutes, seconds = divmod(max(total_seconds, 0), 60)
        return f"{minutes:02d}:{seconds:02d}"
