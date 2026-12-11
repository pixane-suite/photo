"""Moteur IA attaché au programme (Windows) : il s'arrête avec Pixane Photo, même si Photo plante ou est fermé de force.

Un « travail » Windows (job object, KILL_ON_JOB_CLOSE) réunit le moteur lancé par Photo ; quand Photo disparaît, Windows
arrête tout ce qui est dans le travail. Un moteur resté d'une session coupée (port de Photo, ComfyUI de la Suite, plus
de programme parent) est repris : réutilisé, puis arrêté avec Photo. Sans effet hors de Windows.
"""
from __future__ import annotations

import ctypes
import os
import socket
import struct
from ctypes import wintypes
from pathlib import Path

_SOUS_WINDOWS = os.name == "nt"
_travail = None


def _k32():
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateJobObjectW.restype = wintypes.HANDLE
    k.OpenProcess.restype = wintypes.HANDLE
    k.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    k.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
    k.CloseHandle.argtypes = [wintypes.HANDLE]
    k.TerminateProcess.argtypes = [wintypes.HANDLE, ctypes.c_uint]
    k.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
    k.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR,
                                             ctypes.POINTER(wintypes.DWORD)]
    return k


class _Limites(ctypes.Structure):          # JOBOBJECT_EXTENDED_LIMIT_INFORMATION (64 bits)
    _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64),
                ("LimitFlags", wintypes.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
                ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", wintypes.DWORD),
                ("Affinity", ctypes.c_size_t), ("PriorityClass", wintypes.DWORD),
                ("SchedulingClass", wintypes.DWORD),
                ("IoInfo", ctypes.c_uint64 * 6),
                ("ProcessMemoryLimit", ctypes.c_size_t), ("JobMemoryLimit", ctypes.c_size_t),
                ("PeakProcessMemoryUsed", ctypes.c_size_t), ("PeakJobMemoryUsed", ctypes.c_size_t)]


def _le_travail():
    global _travail
    if _travail is None and _SOUS_WINDOWS:
        k = _k32()
        h = k.CreateJobObjectW(None, None)
        if h:
            lim = _Limites()
            lim.LimitFlags = 0x2000           # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
            k.SetInformationJobObject(h, 9, ctypes.byref(lim), ctypes.sizeof(lim))  # 9 : informations étendues
            _travail = h
    return _travail


def attacher(pid: int) -> bool:
    """Met le programme dans le travail de Photo (il s'arrêtera avec lui)."""
    if not _SOUS_WINDOWS or not pid or not _le_travail():
        return False
    k = _k32()
    h = k.OpenProcess(0x0100 | 0x0001, False, pid)   # PROCESS_SET_QUOTA | PROCESS_TERMINATE
    if not h:
        return False
    try:
        return bool(k.AssignProcessToJobObject(_travail, h))
    finally:
        k.CloseHandle(h)


def arreter_programme(pid: int) -> None:
    if not _SOUS_WINDOWS or not pid:
        return
    k = _k32()
    h = k.OpenProcess(0x0001, False, pid)
    if h:
        k.TerminateProcess(h, 0)
        k.CloseHandle(h)


def programme_du_port(port: int) -> int:
    """Programme qui écoute sur ce port (127.0.0.1), 0 si aucun."""
    if not _SOUS_WINDOWS:
        return 0
    ip = ctypes.WinDLL("iphlpapi")
    taille = wintypes.DWORD(0)
    ip.GetExtendedTcpTable(None, ctypes.byref(taille), False, socket.AF_INET, 3, 0)  # 3 : écoute, avec programme
    tampon = ctypes.create_string_buffer(taille.value)
    if taille.value == 0 or ip.GetExtendedTcpTable(tampon, ctypes.byref(taille), False, socket.AF_INET, 3, 0) != 0:
        return 0
    n = struct.unpack_from("<I", tampon, 0)[0]
    for i in range(n):
        _etat, _ip, port_local, _ip2, _port2, pid = struct.unpack_from("<6I", tampon, 4 + 24 * i)
        if socket.ntohs(port_local & 0xFFFF) == port:
            return pid
    return 0


def chemin_du_programme(pid: int) -> str:
    if not _SOUS_WINDOWS or not pid:
        return ""
    k = _k32()
    h = k.OpenProcess(0x1000, False, pid)   # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return ""
    try:
        nom = ctypes.create_unicode_buffer(1024)
        n = wintypes.DWORD(1024)
        return nom.value[:n.value] if k.QueryFullProcessImageNameW(h, 0, nom, ctypes.byref(n)) else ""
    finally:
        k.CloseHandle(h)


def _parents() -> dict[int, int]:
    """Programme -> programme qui l'a lancé (instantané de Windows)."""
    class Entree(ctypes.Structure):
        _fields_ = [("dwSize", wintypes.DWORD), ("cntUsage", wintypes.DWORD), ("th32ProcessID", wintypes.DWORD),
                    ("th32DefaultHeapID", ctypes.c_size_t), ("th32ModuleID", wintypes.DWORD),
                    ("cntThreads", wintypes.DWORD), ("th32ParentProcessID", wintypes.DWORD),
                    ("pcPriClassBase", ctypes.c_long), ("dwFlags", wintypes.DWORD),
                    ("szExeFile", ctypes.c_wchar * 260)]
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
    inst = k.CreateToolhelp32Snapshot(0x2, 0)
    res: dict[int, int] = {}
    if not inst or inst == wintypes.HANDLE(-1).value:
        return res
    e = Entree()
    e.dwSize = ctypes.sizeof(Entree)
    ok = k.Process32FirstW(inst, ctypes.byref(e))
    while ok:
        res[e.th32ProcessID] = e.th32ParentProcessID
        ok = k.Process32NextW(inst, ctypes.byref(e))
    k.CloseHandle(inst)
    return res


def orphelin(port: int, dossier_comfyui: Path) -> tuple[int, int] | None:
    """Moteur de la Suite resté sur ce port sans le programme qui l'a lancé : (lanceur, programme qui écoute)."""
    ecoute = programme_du_port(port)
    if not ecoute:
        return None
    racine = str(Path(dossier_comfyui).resolve().parent).lower() + os.sep

    def de_comfy(pid: int) -> bool:
        c = chemin_du_programme(pid)
        return bool(c) and str(Path(c).resolve()).lower().startswith(racine)

    if not de_comfy(ecoute):
        return None
    parents = _parents()
    tete = ecoute
    p = parents.get(ecoute, 0)
    if p and de_comfy(p):                    # le Python de .venv qui a lancé le vrai Python
        tete = p
    pere = parents.get(tete, 0)
    if pere and pere in parents and chemin_du_programme(pere):
        return None                          # son programme (une autre fenêtre de Photo) tourne encore
    return tete, ecoute
