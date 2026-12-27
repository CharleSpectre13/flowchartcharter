"""Optional Ed25519 house signature. Offline. No vendor.

Hash chain stays required. Signature is extra. No keypair → sig_absent.
Verification never trusts the public key embedded in the receipt; a pinned
trusted key is required before a signature can be accepted.
"""

from __future__ import annotations

import base64
import os
from pathlib import Path
from typing import Any, Dict, Optional, Tuple, Union

from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)
from cryptography.hazmat.primitives.serialization import (
    Encoding,
    NoEncryption,
    PrivateFormat,
    PublicFormat,
)

KeyLike = Union[str, bytes, Path]


def sign_enabled() -> bool:
    if os.environ.get("FCC_HARNESS_PERSIST") == "0":
        return False
    return os.environ.get("FCC_HOUSE_SIGN", "1") != "0"


def _key_dir() -> Path:
    raw = (os.environ.get("FCC_HOUSE_PATH") or "").strip()
    if raw:
        return Path(raw).expanduser().resolve().parent
    from .kill_law import persist_dir

    return persist_dir()


def public_key_path() -> Path:
    return _key_dir() / "house.pub"


def _write_public_key(pub: bytes) -> None:
    path = public_key_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(base64.b64encode(pub).decode("ascii") + "\n", encoding="utf-8")
    try:
        path.chmod(0o644)
    except OSError:
        pass


def load_or_create_keys() -> Optional[Tuple[Ed25519PrivateKey, bytes]]:
    if not sign_enabled():
        return None
    folder = _key_dir()
    folder.mkdir(parents=True, exist_ok=True)
    priv_path = folder / "house.ed25519"
    if priv_path.is_file():
        raw = priv_path.read_bytes()
        priv = Ed25519PrivateKey.from_private_bytes(raw)
    else:
        priv = Ed25519PrivateKey.generate()
        priv_path.write_bytes(
            priv.private_bytes(
                Encoding.Raw,
                PrivateFormat.Raw,
                NoEncryption(),
            )
        )
        try:
            priv_path.chmod(0o600)
        except OSError:
            pass
    pub = priv.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
    _write_public_key(pub)
    return priv, pub


def sign_hash(digest: str) -> Dict[str, str]:
    pair = load_or_create_keys()
    if pair is None:
        return {}
    priv, pub = pair
    sig = priv.sign(digest.encode("utf-8"))
    return {
        "sig_alg": "ed25519",
        "sig": base64.b64encode(sig).decode("ascii"),
        "pub": base64.b64encode(pub).decode("ascii"),
    }


def parse_public_key(raw: KeyLike) -> bytes:
    """Accept raw 32-byte keys, base64, or hex."""
    if isinstance(raw, Path):
        data = raw.read_bytes()
    elif isinstance(raw, bytes):
        data = raw
    else:
        data = str(raw).strip().encode("utf-8")
    if len(data) == 32:
        return data
    text = data.decode("utf-8").strip()
    try:
        decoded = base64.b64decode(text, validate=True)
        if len(decoded) == 32:
            return decoded
    except Exception:  # noqa: BLE001
        pass
    try:
        decoded = bytes.fromhex(text)
        if len(decoded) == 32:
            return decoded
    except ValueError:
        pass
    raise ValueError("trusted public key must be 32 raw bytes, base64, or hex")


def load_trusted_public_key(
    trusted_key: Optional[KeyLike] = None,
) -> Optional[bytes]:
    """Load a pinned verification key from an explicit value, path, or env."""
    if trusted_key is not None:
        path = Path(str(trusted_key)).expanduser()
        if path.is_file():
            return parse_public_key(path)
        return parse_public_key(trusted_key)
    env_path = (os.environ.get("FCC_HOUSE_PUBKEY") or "").strip()
    if env_path:
        candidate = Path(env_path).expanduser()
        if candidate.is_file():
            return parse_public_key(candidate)
        return parse_public_key(env_path)
    local = public_key_path()
    if local.is_file():
        return parse_public_key(local)
    priv_path = _key_dir() / "house.ed25519"
    if priv_path.is_file() and sign_enabled():
        priv = Ed25519PrivateKey.from_private_bytes(priv_path.read_bytes())
        pub = priv.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
        _write_public_key(pub)
        return pub
    return None


def verify_sig(
    receipt: Dict[str, Any],
    *,
    trusted_public_key: Optional[KeyLike] = None,
) -> str:
    """Return sig_ok | sig_bad | sig_absent | sig_untrusted.

    The receipt's embedded ``pub`` is never sufficient. Callers must pin a
    trusted public key (argument, ``FCC_HOUSE_PUBKEY``, or local house.pub).
    """
    sig_b = receipt.get("sig")
    digest = str(receipt.get("hash") or "")
    if not sig_b or not digest:
        return "sig_absent"
    try:
        trusted = load_trusted_public_key(trusted_public_key)
    except Exception:  # noqa: BLE001
        return "sig_bad"
    if trusted is None:
        return "sig_untrusted"
    embedded = receipt.get("pub")
    if embedded:
        try:
            embedded_raw = parse_public_key(str(embedded))
        except Exception:  # noqa: BLE001
            return "sig_bad"
        if embedded_raw != trusted:
            return "sig_bad"
    try:
        pub = Ed25519PublicKey.from_public_bytes(trusted)
        pub.verify(base64.b64decode(str(sig_b)), digest.encode("utf-8"))
        return "sig_ok"
    except Exception:  # noqa: BLE001
        return "sig_bad"
