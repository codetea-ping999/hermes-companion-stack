#!/usr/bin/env python3
"""Read-only registry, deployment plan and explicitly opt-in loopback probes."""
from __future__ import annotations

import argparse
import http.client
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LOCK = ROOT / "stack.lock.json"
MAX_RESPONSE = 64 * 1024
ORDER = ("hermes-guide", "turbofit", "forage", "memory-os", "afterthought")
EXPECTED = {
    "hermes-guide": ("iap/hermes-guide", "MIT", None),
    "turbofit": ("SouthpawIN/turbofit", "MIT", (8091, "/v1/models", "models")),
    "forage": ("aldemaroc/forage", "AGPL-3.0", (3672, "/health", "forage")),
    "memory-os": ("ClaudioDrews/memory-os", "MIT", None),
    "afterthought": ("MrNutellaKeks/hermes-afterthought", "MIT", None),
}


def load_registry(path: Path = LOCK) -> dict:
    # Never fetch or execute material referred to by this registry.
    if path.stat().st_size > MAX_RESPONSE:
        raise ValueError("Registry is too large")
    registry = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(registry, dict) or registry.get("schema_version") != 1:
        raise ValueError("Unsupported registry schema")
    rows = registry.get("components")
    if not isinstance(rows, list) or len(rows) != len(ORDER):
        raise ValueError("Expected exactly five components")
    if not all(isinstance(row, dict) for row in rows):
        raise ValueError("Invalid component record")
    if tuple(row.get("id") for row in rows) != ORDER:
        raise ValueError("Unexpected component list or order")
    for row in rows:
        repo, license_id, probe = EXPECTED[row["id"]]
        if row.get("repo") != repo or row.get("license") != license_id:
            raise ValueError("Unexpected upstream or license")
        if not isinstance(row.get("ref"), str) or not re.fullmatch(r"[0-9a-f]{40}", row["ref"]):
            raise ValueError("Expected a complete upstream commit SHA")
        for key in ("role", "purpose", "required", "setup", "verification", "risk"):
            if not isinstance(row.get(key), str) or not row[key].strip():
                raise ValueError(f"Missing component field: {key}")
        if probe is None:
            if row.get("probe") is not None:
                raise ValueError("Unexpected network probe")
        else:
            if row.get("probe") != dict(zip(("port", "path", "kind"), probe)):
                raise ValueError("Unexpected probe specification")
    return registry


def plan(registry: dict) -> dict:
    return {
        "status": "plan_only",
        "hermes_baseline": registry["hermes_baseline"],
        "actions_executed": [],
        "preconditions": [
            "Use a disposable profile, synthetic data and a known-compatible Hermes build.",
            "Review code/dependencies/licenses at each pinned revision; back up before any change.",
            "Keep services local and separate; approve downloads, external search and delivery individually.",
            "No implicit trust for memory, web text or proactive suggestions. Human approves writes.",
        ],
        "steps": [
            {
                "id": row["id"],
                "source": f"https://github.com/{row['repo']}/tree/{row['ref']}",
                "license": row["license"],
                "role": row["role"],
                "setup": row["setup"],
                "verification": row["verification"],
                "risk": row["risk"],
            }
            for row in registry["components"]
        ],
    }


def probe_endpoint(kind: str, port: int, timeout: float = 2.0) -> dict:
    """Fixed GETs only: no URL/user host, DNS, redirects, auth or proxy use.

    Reports only a small status summary; never echoes a service body or model IDs.
    """
    paths = {"models": "/v1/models", "forage": "/health"}
    if kind not in paths or type(port) is not int or not 1 <= port <= 65535:
        raise ValueError("Invalid loopback probe")
    if not 0 < timeout <= 5:
        raise ValueError("Invalid probe timeout")
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=timeout)
    result = {"endpoint": f"http://127.0.0.1:{port}{paths[kind]}"}
    try:
        conn.request("GET", paths[kind], headers={"Accept": "application/json"})
        response = conn.getresponse()
        result["http_status"] = response.status
        if response.status != 200:
            return {**result, "status": "unhealthy", "reason": "non_200"}
        if response.headers.get_content_type() != "application/json":
            return {**result, "status": "unhealthy", "reason": "unexpected_content_type"}
        body = response.read(MAX_RESPONSE + 1)
        if len(body) > MAX_RESPONSE:
            return {**result, "status": "unhealthy", "reason": "oversized_response"}
        try:
            payload = json.loads(body)
        except (UnicodeDecodeError, json.JSONDecodeError):
            return {**result, "status": "unhealthy", "reason": "invalid_json"}
        if not isinstance(payload, dict):
            return {**result, "status": "unhealthy", "reason": "invalid_schema"}
        if kind == "forage":
            if payload.get("status") != "ok" or payload.get("service") != "forage":
                return {**result, "status": "unhealthy", "reason": "unexpected_service"}
            return {**result, "status": "reachable", "scope": "liveness_only"}
        models = payload.get("data")
        if not isinstance(models, list) or not all(
            isinstance(row, dict) and isinstance(row.get("id"), str) and row["id"]
            for row in models
        ):
            return {**result, "status": "unhealthy", "reason": "invalid_model_list"}
        if not models:
            return {**result, "status": "unhealthy", "reason": "empty_model_list"}
        return {**result, "status": "reachable", "scope": "model_list_only", "model_count": len(models)}
    except (OSError, http.client.HTTPException):
        return {**result, "status": "unreachable", "reason": "connection_or_protocol_error"}
    finally:
        conn.close()


def doctor(registry: dict, probe: bool, forage_port: int, turbofit_port: int) -> dict:
    rows = []
    for row in registry["components"]:
        spec = row["probe"]
        status = "manual_check_required" if spec is None else "not_probed"
        result = {"id": row["id"], "status": status, "next_check": row["verification"]}
        if probe and spec is not None:
            port = forage_port if row["id"] == "forage" else turbofit_port
            result.update(probe_endpoint(spec["kind"], port))
        rows.append(result)
    return {
        "status": "partial_checks_only",
        "hermes_cli_detected": shutil.which("hermes") is not None,
        "network_probes_enabled": probe,
        "components": rows,
    }


def port_number(value: str) -> int:
    n = int(value)
    if not 1 <= n <= 65535:
        raise argparse.ArgumentTypeError("port must be 1..65535")
    return n


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("validate", help="Validate the pinned source registry offline")
    sub.add_parser("plan", help="Print an ordered, non-executing setup plan")
    health = sub.add_parser("doctor", help="Show pending and optionally reachable services")
    health.add_argument("--probe", action="store_true", help="Opt in to two fixed localhost GET probes")
    health.add_argument("--forage-port", type=port_number, default=3672)
    health.add_argument("--turbofit-port", type=port_number, default=8091)
    args = parser.parse_args(argv)
    try:
        registry = load_registry()
        if args.action == "validate":
            output = {"status": "registry_valid", "components": len(registry["components"]), "scope": "structure_only"}
        elif args.action == "plan":
            output = plan(registry)
        else:
            output = doctor(registry, args.probe, args.forage_port, args.turbofit_port)
        print(json.dumps(output, ensure_ascii=False, indent=2))
        if args.action == "doctor" and args.probe and any(
            row["status"] in ("unhealthy", "unreachable") for row in output["components"]
        ):
            return 1
        return 0
    except (OSError, ValueError, KeyError, TypeError):
        print("Registry or probe configuration invalid", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
