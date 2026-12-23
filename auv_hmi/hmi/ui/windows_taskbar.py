"""Windows Shell identity and group icon for the console's native top-level windows."""

from _ctypes import COMError
import ctypes as c
from ctypes import wintypes
import logging
from uuid import UUID

from PySide6.QtCore import QEvent, QObject
from PySide6.QtGui import QPlatformSurfaceEvent


APP_ID = 'Jingsha.AUV.Console'
_GUID = c.c_ubyte * 16
_STORE_IID = _GUID.from_buffer_copy(UUID('886d8eeb-8cf2-4446-8d02-cdba1dbdcf99').bytes_le)
_APP_MODEL = _GUID.from_buffer_copy(UUID('9f4c2855-9f79-4b39-a8d0-e1d42de1d5f3').bytes_le)
_log = logging.getLogger(__name__)


class _PropertyKey(c.Structure):
    _fields_ = [('fmtid', _GUID), ('pid', wintypes.DWORD)]


class _Value(c.Union):
    # PROPVARIANT fits a counted pointer as well as the VT_LPWSTR used here.
    _fields_ = [('text', c.c_wchar_p), ('storage', c.c_void_p * 2)]


class _PropVariant(c.Structure):
    _fields_ = [('vt', wintypes.USHORT), ('reserved', wintypes.USHORT * 3), ('value', _Value)]


_shell = c.oledll.shell32
_shell.SetCurrentProcessExplicitAppUserModelID.argtypes = (c.c_wchar_p,)
_shell.SHGetPropertyStoreForWindow.argtypes = (wintypes.HWND, c.POINTER(_GUID), c.POINTER(c.c_void_p))
_set_value = c.WINFUNCTYPE(c.HRESULT, c.POINTER(_PropertyKey), c.POINTER(_PropVariant))(6, 'SetValue')
_release = c.WINFUNCTYPE(wintypes.ULONG)(2, 'Release')


def set_process_id():
    try:
        _shell.SetCurrentProcessExplicitAppUserModelID(APP_ID)
    except OSError as error:
        _log.warning('无法设置任务栏分组标识：%s', error)


class TaskbarWindow(QObject):
    """Set the relaunch properties before ID, and clear them before HWND destruction."""

    def __init__(self, window, command, icon_path, display_name):
        hwnd = int(window.winId())
        handle = window.windowHandle()
        super().__init__(handle)
        self.hwnd = hwnd
        # PKEY_AppUserModel_RelaunchCommand, RelaunchIconResource, RelaunchDisplayNameResource, ID.
        self.properties = ((2, command), (3, f'{icon_path},0'), (4, display_name), (5, APP_ID))
        handle.installEventFilter(self)
        self._write()

    def _write(self, clear=False):
        store = c.c_void_p()
        try:
            _shell.SHGetPropertyStoreForWindow(self.hwnd, c.byref(_STORE_IID), c.byref(store))
            for pid, text in self.properties:
                key = _PropertyKey(_APP_MODEL, pid)
                variant = _PropVariant()  # VT_EMPTY releases the window's property.
                if not clear:
                    variant.vt = 31  # VT_LPWSTR, copied by IPropertyStore::SetValue.
                    variant.value.text = text
                _set_value(store, c.byref(key), c.byref(variant))
        except (OSError, COMError) as error:
            _log.warning('无法更新任务栏窗口属性：%s', error)
        finally:
            if store:
                _release(store)

    def eventFilter(self, window, event):
        if event.type() == QEvent.Type.PlatformSurface:
            if event.surfaceEventType() == QPlatformSurfaceEvent.SurfaceEventType.SurfaceAboutToBeDestroyed:
                self._write(clear=True)
            else:
                self.hwnd = int(window.winId())
                self._write()
        return False
