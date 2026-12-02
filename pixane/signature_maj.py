"""Mises à jour signées de la Suite Pixane : chaque version publiée contient « pixane-maj.json » (produit, version,
nom, taille et empreinte SHA-256 de l'installateur) et « pixane-maj.json.sig », sa signature (ECDSA P-256 et
SHA-256) faite par l'auteur avec sa clé privée. Pixane la vérifie avec la clé publique de la Suite qu'il contient
(cle-publique-maj.pem, à côté de ce fichier) : un installateur non signé par l'auteur n'est pas installé.
Vérification par la cryptographie de Windows (CNG), sans bibliothèque en plus."""
from __future__ import annotations

import base64
import ctypes
import hashlib
import json
from ctypes import wintypes
from pathlib import Path

CLE = Path(__file__).with_name("cle-publique-maj.pem")
MANIFESTE = "pixane-maj.json"


def cle_publique() -> bytes:
    """Clé publique de la Suite ; vide si absente (copie modifiée) : les mises à jour sont vérifiées comme avant."""
    try:
        return CLE.read_bytes().strip()
    except OSError:
        return b""


def verifier(donnees: bytes, signature_b64: bytes | str, pem: bytes) -> bool:
    """Vrai si signature_b64 (r||s, 64 octets en base64) est la signature de donnees par la clé privée qui va avec
    pem (clé publique PEM, SubjectPublicKeyInfo, courbe P-256)."""
    try:
        corps = b"".join(l.strip() for l in pem.splitlines() if l.strip() and not l.strip().startswith(b"-----"))
        der = base64.b64decode(corps, validate=True)
        sig = base64.b64decode(signature_b64.strip() if isinstance(signature_b64, bytes) else signature_b64.strip().encode(),
                               validate=True)
    except (ValueError, TypeError):
        return False
    if not der or len(sig) != 64:
        return False
    crypt32 = ctypes.WinDLL("crypt32")
    bcrypt = ctypes.WinDLL("bcrypt")
    kernel32 = ctypes.WinDLL("kernel32")
    crypt32.CryptDecodeObjectEx.argtypes = [wintypes.DWORD, ctypes.c_void_p, ctypes.c_char_p, wintypes.DWORD,
                                            wintypes.DWORD, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p),
                                            ctypes.POINTER(wintypes.DWORD)]
    crypt32.CryptDecodeObjectEx.restype = wintypes.BOOL
    crypt32.CryptImportPublicKeyInfoEx2.argtypes = [wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD, ctypes.c_void_p,
                                                    ctypes.POINTER(ctypes.c_void_p)]
    crypt32.CryptImportPublicKeyInfoEx2.restype = wintypes.BOOL
    kernel32.LocalFree.argtypes = [ctypes.c_void_p]
    bcrypt.BCryptGetProperty.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_void_p, wintypes.ULONG,
                                         ctypes.POINTER(wintypes.ULONG), wintypes.ULONG]
    bcrypt.BCryptGetProperty.restype = ctypes.c_long
    bcrypt.BCryptVerifySignature.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_char_p, wintypes.ULONG,
                                             ctypes.c_char_p, wintypes.ULONG, wintypes.ULONG]
    bcrypt.BCryptVerifySignature.restype = ctypes.c_long
    bcrypt.BCryptDestroyKey.argtypes = [ctypes.c_void_p]
    info = ctypes.c_void_p()
    taille = wintypes.DWORD()
    # X509_ASN_ENCODING = 1, X509_PUBLIC_KEY_INFO = 8, CRYPT_DECODE_ALLOC_FLAG = 0x8000
    if not crypt32.CryptDecodeObjectEx(1, ctypes.c_void_p(8), der, len(der), 0x8000, None, ctypes.byref(info),
                                       ctypes.byref(taille)):
        return False
    cle = ctypes.c_void_p()
    importee = crypt32.CryptImportPublicKeyInfoEx2(1, info, 0, None, ctypes.byref(cle))
    kernel32.LocalFree(info)
    if not importee:
        return False
    try:
        nom = ctypes.create_unicode_buffer(64)
        lu = wintypes.ULONG()
        if bcrypt.BCryptGetProperty(cle, "AlgorithmName", nom, ctypes.sizeof(nom), ctypes.byref(lu), 0) != 0 \
                or nom.value != "ECDSA_P256":
            return False
        return bcrypt.BCryptVerifySignature(cle, None, hashlib.sha256(donnees).digest(), 32, sig, 64, 0) == 0
    finally:
        bcrypt.BCryptDestroyKey(cle)


def fichier_du_manifeste(manifeste: bytes, produit: str, version: str, nom: str) -> dict | None:
    """{taille, sha256} du fichier « nom » dans un pixane-maj.json vérifié, pour ce produit et cette version."""
    try:
        o = json.loads(manifeste.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return None
    if not isinstance(o, dict) or o.get("produit") != produit or o.get("version") != version:
        return None
    for f in o.get("fichiers") or []:
        if not isinstance(f, dict):
            continue
        e = str(f.get("sha256", "")).lower()
        t = f.get("taille")
        if f.get("nom") == nom and len(e) == 64 and isinstance(t, int) and t > 0:
            return {"taille": t, "sha256": e}
    return None
