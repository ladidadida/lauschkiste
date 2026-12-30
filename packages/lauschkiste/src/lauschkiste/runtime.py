"""What is known about the running process: its start, the source it runs from and the signal that stops it."""

import time
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Runtime:
    #: Seconds since the epoch
    started_at: float = field(default_factory=time.time)
    git_state: str = ''
    #: The signal that started the shutdown (e.g. ``signal.SIGINT`` for Ctrl-C), None before
    shutdown_signal: Optional[int] = None


runtime = Runtime()
