from timers.timer_manager import TimerConfig, TimerManager

POMODORO_CONFIG = TimerConfig(
    name="Pomodoro",
    work_minutes=25,
    break_minutes=5,
    long_break_minutes=15,
    cycles_before_long_break=4,
)


def create_pomodoro_timer() -> TimerManager:
    return TimerManager(POMODORO_CONFIG)
