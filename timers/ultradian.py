from timers.timer_manager import TimerConfig, TimerManager

ULTRADIAN_CONFIG = TimerConfig(
    name="Ultradiano",
    work_minutes=90,
    break_minutes=20,
)


def create_ultradian_timer() -> TimerManager:
    return TimerManager(ULTRADIAN_CONFIG)
