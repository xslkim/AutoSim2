"""One permanent, process-safe role claim per BJ06 agent, in one local checkout."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import secrets


CLAIMS = Path(__file__).resolve().parents[1] / "outputs/beijing_local/bj06-claims"


def _paths(role):
    if type(role) not in (int, str) or str(role) not in ("1", "2", "3", "4", "5"):
        raise ValueError("BJ06 角色编号只能是 1 至 5")
    return CLAIMS / f"role-{role}.json", CLAIMS / f"role-{role}.done.json"


def state(role):
    record, done = _paths(role)
    if done.exists():
        return "done"
    return "active" if record.exists() else "open"


def _create(path, role, **fields):
    # Exclusive creation is the only ownership decision. Even a crashed writer's
    # incomplete record remains reserved until the coordinator investigates.
    data = dict(role=int(role), utc=datetime.now(timezone.utc).isoformat(),
                pid=os.getpid(), **fields)
    try:
        with path.open("x", encoding="utf8") as f:
            json.dump(data, f, indent=2)
            f.write("\n")
    except FileExistsError:
        _unavailable(role)


def _unavailable(role):
    if state(role) == "done":
        raise ValueError(f"BJ06 Agent {role} 已完成，不能重复领取或写入")
    raise ValueError(f"BJ06 Agent {role} 已被占用。请使用原会话令牌继续，其他会话停止写入")


def claim(role):
    record, done = _paths(role)
    CLAIMS.mkdir(parents=True, exist_ok=True)
    if done.exists():
        _unavailable(role)
    token = secrets.token_hex(8)
    _create(record, role, token_sha256=hashlib.sha256(token.encode()).hexdigest())
    return token


def verify(role, token):
    record, done = _paths(role)
    if done.exists():
        _unavailable(role)
    try:
        data = json.loads(record.read_bytes())
        if data["role"] != int(role):
            raise ValueError("role mismatch")
        stored = bytes.fromhex(data["token_sha256"])
    except FileNotFoundError as e:
        raise ValueError(f"BJ06 Agent {role} 尚未领取，请先领取") from e
    except (TypeError, ValueError, KeyError) as e:
        raise ValueError(f"BJ06 Agent {role} 占用记录异常，请协调端核实，禁止接管") from e
    if (not isinstance(token, str) or not token.isascii()
            or not secrets.compare_digest(stored, hashlib.sha256(token.encode()).digest())):
        raise ValueError(f"BJ06 Agent {role} 令牌不符，禁止写入")


def finish(role, token):
    verify(role, token)
    _, done = _paths(role)
    _create(done, role, status="done")
