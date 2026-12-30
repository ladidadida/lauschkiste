"""Contract shared by core modules and plugins. See documentation/developers/core-and-plugins.md."""

from lauschkiste.framework.context import Context, ModuleConfig
from lauschkiste.framework.declarations import ExtensionPoint, action, event, extension_point, query
from lauschkiste.framework.errors import ActionError, ContractError, OperationError
from lauschkiste.framework.module import CoreModule, Module, Plugin
from lauschkiste.framework.settings import ActionEntry
from lauschkiste.framework.version import CONTRACT_VERSION

__all__ = [
    'CONTRACT_VERSION', 'ActionEntry', 'ActionError', 'Context', 'ContractError', 'CoreModule', 'ExtensionPoint', 'Module',
    'ModuleConfig', 'OperationError', 'Plugin', 'action', 'event', 'extension_point', 'query',
]
