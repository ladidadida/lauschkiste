"""Access to BlueZ over the system D-Bus: a mirror of its objects, calls, and the pairing agent."""

import logging
import threading
from concurrent.futures import Future
from typing import Any, Callable, Dict, List, Optional, Tuple

from jeepney import DBusAddress, HeaderFields, MatchRule, MessageType, Properties, new_error, new_method_call, \
    new_method_return
from jeepney.bus_messages import message_bus
from jeepney.io.threading import open_dbus_connection

logger = logging.getLogger('lauschkiste.phone_audio')

SERVICE = 'org.bluez'
ADAPTER = 'org.bluez.Adapter1'
DEVICE = 'org.bluez.Device1'
TRANSPORT = 'org.bluez.MediaTransport1'
PLAYER = 'org.bluez.MediaPlayer1'
CONTROL = 'org.bluez.MediaControl1'
AGENT = 'org.bluez.Agent1'
AGENT_PATH = '/de/lauschkiste/agent'
OBJECT_MANAGER = 'org.freedesktop.DBus.ObjectManager'
PROPERTIES = 'org.freedesktop.DBus.Properties'
REJECTED = 'org.bluez.Error.Rejected'

CALL_TIMEOUT = 5.0


class BluezError(Exception):
    """A call failed; ``name`` is the D-Bus error name."""

    def __init__(self, name: str, message: str = ''):
        super().__init__(message or name)
        self.name = name


def _plain(properties: Dict[str, Tuple[str, Any]]) -> Dict[str, Any]:
    """D-Bus variants without their signatures."""
    return {key: _plain(value) if signature == 'a{sv}' else value for key, (signature, value) in properties.items()}


class Bluez:
    """One connection with a thread that reads it.

    ``on_change()`` is called from that thread after every change of ``objects``; ``authorize(request, device path)``
    decides there about a request to the agent (``'pair'`` or ``'connect'``). Neither may call BlueZ and wait."""

    def __init__(self, on_change: Callable[[], None], authorize: Callable[[str, str], bool]):
        self._on_change = on_change
        self._authorize = authorize
        self._connection: Any = None
        self._lock = threading.Lock()
        self._pending: Dict[int, Future] = {}
        self._owner: Optional[str] = None
        self._thread: Optional[threading.Thread] = None
        self._closing = False
        #: path -> interface -> properties
        self.objects: Dict[str, Dict[str, Dict[str, Any]]] = {}

    # -- connection -----------------------------------------------------------------------------

    def open(self) -> None:
        self._connection = open_dbus_connection(bus='SYSTEM')
        self._thread = threading.Thread(target=self._read, name='phone_audio.dbus', daemon=True)
        self._thread.start()
        for rule in (MatchRule(type='signal', sender=SERVICE),
                     MatchRule(type='signal', sender='org.freedesktop.DBus', interface='org.freedesktop.DBus',
                               member='NameOwnerChanged')):
            if rule.header_fields.get('member'):
                rule.add_arg_condition(0, SERVICE)
            self._request(message_bus.AddMatch(rule))
        self.refresh()

    def close(self) -> None:
        self._closing = True
        if self._connection is not None:
            self._connection.close()

    @property
    def available(self) -> bool:
        return self._owner is not None

    def refresh(self) -> None:
        """Read all objects and register the agent; also after bluetoothd was started again."""
        try:
            owner = self._request(message_bus.GetNameOwner(SERVICE))[0]
        except BluezError:
            self._owner = None
            self.objects = {}
            return
        found = self.call('/', OBJECT_MANAGER, 'GetManagedObjects')[0]
        with self._lock:
            self.objects = {path: {name: _plain(values) for name, values in interfaces.items()}
                            for path, interfaces in found.items()}
            self._owner = owner
        self._register_agent()

    def _register_agent(self) -> None:
        manager = 'org.bluez.AgentManager1'
        try:
            self.call('/org/bluez', manager, 'RegisterAgent', 'os', (AGENT_PATH, 'NoInputNoOutput'))
        except BluezError as error:
            if not error.name.endswith('AlreadyExists'):
                raise
        self.call('/org/bluez', manager, 'RequestDefaultAgent', 'o', (AGENT_PATH,))

    # -- calls ----------------------------------------------------------------------------------

    def _request(self, message, timeout: float = CALL_TIMEOUT) -> tuple:
        serial = next(self._connection.outgoing_serial)
        future: Future = Future()
        with self._lock:
            self._pending[serial] = future
        try:
            self._connection.send(message, serial=serial)
            return future.result(timeout)
        except TimeoutError:
            raise BluezError('timeout', 'BlueZ did not answer in time') from None
        except OSError as error:
            raise BluezError('disconnected', str(error)) from None
        finally:
            with self._lock:
                self._pending.pop(serial, None)

    def call(self, path: str, interface: str, method: str, signature: Optional[str] = None, body: tuple = (),
             timeout: float = CALL_TIMEOUT) -> tuple:
        address = DBusAddress(path, SERVICE, interface)
        return self._request(new_method_call(address, method, signature, body), timeout)

    def send(self, path: str, interface: str, method: str) -> None:
        """Call without waiting for the answer."""
        try:
            self._connection.send(new_method_call(DBusAddress(path, SERVICE, interface), method))
        except (OSError, AttributeError) as error:
            logger.warning(f"{method} could not be sent: {error}")

    def set(self, path: str, interface: str, name: str, signature: str, value: Any) -> None:
        self._request(Properties(DBusAddress(path, SERVICE, interface)).set(name, signature, value))

    def get(self, path: str, interface: str, name: str) -> Any:
        return self._request(Properties(DBusAddress(path, SERVICE, interface)).get(name))[0][1]

    # -- incoming -------------------------------------------------------------------------------

    def _read(self) -> None:
        while not self._closing:
            try:
                message = self._connection.receive()
            except Exception as error:
                if not self._closing:
                    logger.error(f"The connection to D-Bus broke: {error}")
                    self._owner = None
                    self.objects = {}
                    self._on_change()
                return
            try:
                self._handle(message)
            except Exception:
                logger.exception('A D-Bus message could not be handled')

    def _handle(self, message) -> None:
        kind = message.header.message_type
        fields = message.header.fields
        if kind in (MessageType.method_return, MessageType.error):
            with self._lock:
                future = self._pending.get(fields.get(HeaderFields.reply_serial, -1))
            if future is not None and not future.done():
                if kind is MessageType.error:
                    text = str(message.body[0]) if message.body else ''
                    future.set_exception(BluezError(fields.get(HeaderFields.error_name, 'error'), text))
                else:
                    future.set_result(message.body)
        elif kind is MessageType.method_call:
            self._agent_call(message, fields)
        elif kind is MessageType.signal:
            self._signal(message, fields)

    def _agent_call(self, message, fields) -> None:
        if fields.get(HeaderFields.interface) != AGENT or fields.get(HeaderFields.sender) != self._owner:
            self._connection.send(new_error(message, 'org.freedesktop.DBus.Error.UnknownMethod'))
            return
        method = fields.get(HeaderFields.member)
        if method in ('Release', 'Cancel'):
            self._connection.send(new_method_return(message))
            return
        request = {'RequestAuthorization': 'pair', 'RequestConfirmation': 'pair', 'AuthorizeService': 'connect'}.get(
            str(method))
        if request and self._authorize(request, message.body[0]):
            self._connection.send(new_method_return(message))
        else:
            self._connection.send(new_error(message, REJECTED, 's', ('Not allowed',)))

    def _signal(self, message, fields) -> None:
        member, path = fields.get(HeaderFields.member), fields.get(HeaderFields.path)
        if member == 'NameOwnerChanged':
            self._owner = None
            self.objects = {}
            if message.body[2]:
                threading.Thread(target=self._reconnected, name='phone_audio.refresh', daemon=True).start()
        elif member == 'InterfacesAdded':
            path, interfaces = message.body
            with self._lock:
                known = self.objects.setdefault(path, {})
                known.update({name: _plain(values) for name, values in interfaces.items()})
        elif member == 'InterfacesRemoved':
            path, interfaces = message.body
            with self._lock:
                for name in interfaces:
                    self.objects.get(path, {}).pop(name, None)
                if not self.objects.get(path):
                    self.objects.pop(path, None)
        elif member == 'PropertiesChanged':
            interface, changed, invalidated = message.body
            with self._lock:
                properties = self.objects.setdefault(path, {}).setdefault(interface, {})
                properties.update(_plain(changed))
                for name in invalidated:
                    properties.pop(name, None)
        else:
            return
        self._on_change()

    def _reconnected(self) -> None:
        try:
            self.refresh()
        except BluezError as error:
            logger.error(f"BlueZ started again, but could not be read: {error}")
        self._on_change()

    # -- the mirror -----------------------------------------------------------------------------

    def find(self, interface: str, below: str = '/') -> List[Tuple[str, Dict[str, Any]]]:
        """(path, properties) of the objects with an interface, below a path."""
        prefix = below.rstrip('/') + '/'
        with self._lock:
            return [(path, dict(interfaces[interface])) for path, interfaces in sorted(self.objects.items())
                    if interface in interfaces and path.startswith(prefix)]

    def properties(self, path: str, interface: str) -> Dict[str, Any]:
        with self._lock:
            return dict(self.objects.get(path, {}).get(interface, {}))
