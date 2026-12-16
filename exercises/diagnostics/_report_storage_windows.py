"""Win32 directory pinning and private directory creation for report storage."""

import ctypes as ct
from ctypes import wintypes as wt
from pathlib import Path


_PRIVATE_ACES = "(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)(A;OICI;FA;;;OW)"
_DACL_INFORMATION = 0x4
_DIRECTORY_ATTRIBUTE = 0x10
_REPARSE_ATTRIBUTE = 0x400


class _SecurityAttributes(ct.Structure):
    _fields_ = [("length", wt.DWORD), ("descriptor", wt.LPVOID), ("inherit_handle", wt.BOOL)]


class _AttributeTag(ct.Structure):
    _fields_ = [("attributes", wt.DWORD), ("tag", wt.DWORD)]


class _FileId(ct.Structure):
    _fields_ = [("volume", ct.c_ulonglong), ("identifier", ct.c_ubyte * 16)]


def _bind(library, name, result, *arguments):
    function = getattr(library, name)
    function.restype = result
    function.argtypes = arguments
    return function


class WindowsDirectories:
    def __init__(self, anchor: str):
        kernel = ct.WinDLL("kernel32", use_last_error=True)
        security = ct.WinDLL("advapi32", use_last_error=True)
        drive_type = _bind(kernel, "GetDriveTypeW", wt.UINT, wt.LPCWSTR)
        if len(anchor) != 3 or anchor[1:] != ":\\" or drive_type(anchor) != 3:  # DRIVE_FIXED
            raise OSError("Reporting requires a local fixed volume")
        self._open = _bind(kernel, "CreateFileW", wt.HANDLE, wt.LPCWSTR, wt.DWORD, wt.DWORD,
                           wt.LPVOID, wt.DWORD, wt.DWORD, wt.HANDLE)
        self.close = _bind(kernel, "CloseHandle", wt.BOOL, wt.HANDLE)
        self._attributes = _bind(kernel, "GetFileInformationByHandleEx", wt.BOOL,
                                 wt.HANDLE, ct.c_int, wt.LPVOID, wt.DWORD)
        self._mkdir = _bind(kernel, "CreateDirectoryW", wt.BOOL, wt.LPCWSTR, ct.POINTER(_SecurityAttributes))
        self._free = _bind(kernel, "LocalFree", wt.HLOCAL, wt.HLOCAL)
        self._make_sd = _bind(security, "ConvertStringSecurityDescriptorToSecurityDescriptorW", wt.BOOL,
                              wt.LPCWSTR, wt.DWORD, ct.POINTER(wt.LPVOID), wt.LPVOID)
        self._get_sd = _bind(security, "GetSecurityInfo", wt.DWORD, wt.HANDLE, ct.c_int, wt.DWORD,
                             wt.LPVOID, wt.LPVOID, wt.LPVOID, wt.LPVOID, ct.POINTER(wt.LPVOID))
        self._format_sd = _bind(security, "ConvertSecurityDescriptorToStringSecurityDescriptorW", wt.BOOL,
                                wt.LPVOID, wt.DWORD, wt.DWORD, ct.POINTER(wt.LPWSTR), wt.LPVOID)

    def open(self, path: Path, *, private: bool):
        # Open the final component itself. Share reads and writes, but deny delete access.
        # LIST_DIRECTORY makes the handle participate in Windows data sharing checks.
        access = 0x81 | (0x20000 if private else 0)
        handle = self._open(str(path), access, 3, None, 3, 0x02200000, None)
        if handle == wt.HANDLE(-1).value:
            raise ct.WinError(ct.get_last_error())
        return handle

    def verify(self, handle, path: Path, *, private: bool) -> None:
        identity = self._identity(handle)
        current = self.open(path, private=False)
        try:
            if self._identity(current) != identity:
                raise OSError("Report directory identity changed")
        finally:
            self.close(current)
        if private:
            self._verify_acl(handle)

    def _identity(self, handle) -> tuple[int, bytes]:
        info = _AttributeTag()
        if not self._attributes(handle, 9, ct.byref(info), ct.sizeof(info)):  # FileAttributeTagInfo
            raise ct.WinError(ct.get_last_error())
        if not info.attributes & _DIRECTORY_ATTRIBUTE or info.attributes & _REPARSE_ATTRIBUTE:
            raise OSError("Unsafe report directory")
        identity = _FileId()
        if not self._attributes(handle, 18, ct.byref(identity), ct.sizeof(identity)):  # FileIdInfo
            raise ct.WinError(ct.get_last_error())
        return identity.volume, bytes(identity.identifier)

    def _verify_acl(self, handle) -> None:
        descriptor = wt.LPVOID()
        error = self._get_sd(handle, 1, _DACL_INFORMATION, None, None, None, None, ct.byref(descriptor))
        if error:
            raise ct.WinError(error)
        text = wt.LPWSTR()
        try:
            if not self._format_sd(descriptor, 1, _DACL_INFORMATION, ct.byref(text), None):
                raise ct.WinError(ct.get_last_error())
            flags, _, aces = text.value.partition("(")
            if flags not in {"D:P", "D:PAI", "D:PAR", "D:PARAI"} or "(" + aces != _PRIVATE_ACES:
                raise OSError("Report directory ACL is not private")
        finally:
            self._free(text)
            self._free(descriptor)

    def mkdir(self, path: Path) -> None:
        descriptor = wt.LPVOID()
        if not self._make_sd("D:P" + _PRIVATE_ACES, 1, ct.byref(descriptor), None):
            raise ct.WinError(ct.get_last_error())
        try:
            attributes = _SecurityAttributes(ct.sizeof(_SecurityAttributes), descriptor, False)
            if not self._mkdir(str(path), ct.byref(attributes)):
                raise ct.WinError(ct.get_last_error())
        finally:
            self._free(descriptor)
