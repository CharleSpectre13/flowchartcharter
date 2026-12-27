"""Halt Law — scoped stop button per workspace / tenant.

Optional wrappers are bypasses. ActionUnit.execute consults this module.
Persist is opt-in (FCC_HARNESS_PERSIST=1 or HarnessKernel persist=True).
Kill-switch state and artifact directories are isolated per workspace so
parallel or multi-tenant runs cannot clobber each other.
"""

from __future__ import annotations

import json
import os
import re
import time
from contextvars import ContextVar
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional

_SAFE_ID = re.compile(r"[^A-Za-z0-9._-]+")
_workspace_var: ContextVar[str] = ContextVar("fcc_workspace_id", default="")
_runtime_override: ContextVar[str] = ContextVar("fcc_runtime_dir", default="")


def _sanitize_workspace(raw: str) -> str:
    cleaned = _SAFE_ID.sub("-", (raw or "").strip())[:80].strip("-._")
    return cleaned or "default"


def resolve_workspace_id(explicit: Optional[str] = None) -> str:
    if explicit and str(explicit).strip():
        return _sanitize_workspace(str(explicit))
    current = (_workspace_var.get() or "").strip()
    if current:
        return _sanitize_workspace(current)
    for key in ("FCC_WORKSPACE", "FCC_TENANT_ID"):
        value = (os.environ.get(key) or "").strip()
        if value:
            return _sanitize_workspace(value)
    return "default"


def set_workspace(workspace_id: Optional[str] = None) -> str:
    wid = resolve_workspace_id(workspace_id) if workspace_id else resolve_workspace_id()
    _workspace_var.set(wid)
    return wid


def set_runtime_dir(path: Optional[str | Path] = None) -> Optional[Path]:
    if path is None or str(path).strip() == "":
        _runtime_override.set("")
        return None
    resolved = Path(path).expanduser()
    _runtime_override.set(str(resolved))
    return resolved


def default_runtime_root() -> Path:
    override = (_runtime_override.get() or "").strip()
    if override:
        return Path(override).expanduser()
    for key in ("FCC_RUNTIME_DIR", "FCC_HARNESS_DIR"):
        raw = (os.environ.get(key) or "").strip()
        if raw:
            return Path(raw).expanduser()
    return Path.cwd() / ".fcc-runtime"


@dataclass
class _Scope:
    workspace_id: str
    persist_dir: Optional[Path] = None
    kill: Any = None
    sandbox: Any = None
    persist: bool = False


_scopes: Dict[str, _Scope] = {}
# Process-global persist flag kept for persist_enabled() fallback.
_persist = False


def _scope(workspace_id: Optional[str] = None) -> _Scope:
    wid = resolve_workspace_id(workspace_id)
    found = _scopes.get(wid)
    if found is None:
        found = _Scope(workspace_id=wid)
        _scopes[wid] = found
    return found


def persist_enabled() -> bool:
    env = os.environ.get("FCC_HARNESS_PERSIST", "0")
    if env == "1":
        return True
    if env == "0":
        return False
    scope = _scope()
    if scope.persist:
        return True
    return _persist


def persist_dir(
    path: Optional[str | Path] = None,
    *,
    workspace_id: Optional[str] = None,
) -> Path:
    """Return the runtime directory for this workspace.

    Resolution order:
      1. explicit ``path`` argument
      2. scope-local persist_dir set via ``bind`` / ``set_runtime_dir``
      3. ``FCC_HARNESS_DIR`` (exact path, Wave 1 compatible)
      4. ``FCC_RUNTIME_DIR/<workspace>`` or ``<cwd>/.fcc-runtime/<workspace>``
    Never defaults to the shared ``/workspace/artifacts/fcc_harness`` path.
    """
    if path is not None and str(path).strip():
        dest = Path(path).expanduser()
        dest.mkdir(parents=True, exist_ok=True)
        return dest
    scope = _scope(workspace_id)
    if scope.persist_dir is not None:
        dest = Path(scope.persist_dir)
        dest.mkdir(parents=True, exist_ok=True)
        return dest
    override = (_runtime_override.get() or "").strip()
    harness = (os.environ.get("FCC_HARNESS_DIR") or "").strip()
    runtime = (os.environ.get("FCC_RUNTIME_DIR") or "").strip()
    if override:
        dest = Path(override).expanduser()
    elif harness:
        dest = Path(harness).expanduser()
    elif runtime:
        dest = Path(runtime).expanduser() / scope.workspace_id
    else:
        dest = Path.cwd() / ".fcc-runtime" / scope.workspace_id
    dest.mkdir(parents=True, exist_ok=True)
    return dest


def bind(
    kill: Any,
    sandbox: Any = None,
    *,
    persist: bool = False,
    workspace_id: Optional[str] = None,
    persist_dir_path: Optional[str | Path] = None,
) -> None:
    """Install the KillSwitch for the current workspace. Last bind wins in-scope."""
    global _persist
    wid = set_workspace(workspace_id) if workspace_id else resolve_workspace_id()
    scope = _scope(wid)
    if persist_dir_path is not None and str(persist_dir_path).strip():
        scope.persist_dir = Path(persist_dir_path).expanduser()
    if kill is not None and hasattr(kill, "workspace_id"):
        kill.workspace_id = wid
    scope.kill = kill
    if sandbox is not None:
        scope.sandbox = sandbox
    if persist:
        scope.persist = True
        _persist = True
        restore(kill, workspace_id=wid)
    else:
        scope.persist = persist_enabled()
        if scope.persist:
            restore(kill, workspace_id=wid)


def current_kill() -> Any:
    scope = _scope()
    if scope.kill is None:
        from .harness import KillSwitch

        scope.kill = KillSwitch(workspace_id=scope.workspace_id)
        if persist_enabled():
            restore(scope.kill, workspace_id=scope.workspace_id)
    return scope.kill


def current_sandbox() -> Any:
    return _scope().sandbox


def restore(kill: Any, *, workspace_id: Optional[str] = None) -> None:
    path = persist_dir(workspace_id=workspace_id) / "halt.json"
    if not path.is_file():
        return
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return
    if str(data.get("state") or "") == "HALTED":
        kill.halt(str(data.get("reason") or "restored"))


def write_halt(reason: str, *, workspace_id: Optional[str] = None) -> None:
    if not persist_enabled():
        return
    dest = persist_dir(workspace_id=workspace_id)
    path = dest / "halt.json"
    blob = {
        "state": "HALTED",
        "reason": reason,
        "at": time.time(),
        "workspace_id": resolve_workspace_id(workspace_id),
    }
    path.write_text(json.dumps(blob, indent=2), encoding="utf-8")
    fail_path = dest / "known_failures.jsonl"
    with fail_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({"event": "halt", **blob}) + "\n")


def clear_halt(*, workspace_id: Optional[str] = None) -> None:
    if not persist_enabled():
        return
    path = persist_dir(workspace_id=workspace_id) / "halt.json"
    try:
        path.unlink()
    except OSError:
        pass


def refuse_side_effect(action_type: str = "") -> Optional[str]:
    """Return a reason string if the side-effect must not run."""
    kill = current_kill()
    if kill is not None and not getattr(kill, "armed", True):
        return "kill_switch_halted"
    sandbox = current_sandbox()
    if sandbox is None:
        return None
    if hasattr(sandbox, "circuit_open") and sandbox.circuit_open():
        return "circuit_breaker_open"
    kind = (action_type or "").strip()
    if kind and kind not in ("llm_live",):
        allow = getattr(getattr(sandbox, "policy", None), "allowlist", None)
        if allow is not None and kind not in allow:
            from .extras.execution_sandbox import ALLOWED_ACTIONS

            if kind not in ALLOWED_ACTIONS:
                return "action_not_allowlisted"
    return None


def apply_sandbox_policy(unit: Any, config: dict) -> None:
    """Playpen wins. Caller cannot unset dry-run via payload."""
    sandbox = current_sandbox()
    if sandbox is None:
        return
    policy = getattr(sandbox, "policy", None)
    if policy is None:
        return
    if bool(getattr(policy, "dry_run", True)) or not bool(
        getattr(policy, "network_allowed", False)
    ):
        config["dry_run"] = True
        if hasattr(unit, "dry_run"):
            unit.dry_run = True


def reset_runtime_scopes() -> None:
    """Test helper: drop in-memory workspace scopes. Does not delete files."""
    global _persist
    _scopes.clear()
    _persist = False
    _workspace_var.set("")
    _runtime_override.set("")


def list_workspace_ids() -> list[str]:
    return sorted(_scopes)
