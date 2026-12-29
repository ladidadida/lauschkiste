"""The sound of phones in the sound server: it starts muted (see the setup step) and is let through when a phone may play."""

import logging
from typing import Any

logger = logging.getLogger('lauschkiste.phone_audio')

STREAM_PREFIX = 'bluez_input.'


class PhoneSound:
    def __init__(self):
        self._pulse: Any = None

    def set_muted(self, muted: bool) -> bool:
        """False if there is no sound of a phone (yet)."""
        try:
            if self._pulse is None:
                import pulsectl
                self._pulse = pulsectl.Pulse('lauschkiste-phone')
            streams = [stream for stream in self._pulse.sink_input_list()
                       if str(stream.proplist.get('node.name', '')).startswith(STREAM_PREFIX)]
            for stream in streams:
                if bool(stream.mute) != muted:
                    self._pulse.mute(stream, muted)
            return bool(streams)
        except Exception as error:
            logger.warning(f"The sound of the phone could not be {'muted' if muted else 'let through'}: {error}")
            self.close()
            return False

    def close(self) -> None:
        pulse, self._pulse = self._pulse, None
        if pulse is not None:
            pulse.close()
