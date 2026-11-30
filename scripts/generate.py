"""Render tools/*.yaml, tools/*.py and provider/taplio.yaml from taplio_api/operations.py.

Run from the repository root:  python scripts/generate.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from taplio_api.operations import OPERATIONS

AUTHOR = "taplio"
LINKEDIN_NOTE = (
    " This acts on LinkedIn under the user's name: only call it when the user explicitly asked for it."
)


def i18n(en: str, zh: str | None = None) -> dict[str, str]:
    out = {"en_US": en}
    if zh:
        out["zh_Hans"] = zh
    return out


def param_yaml(p: dict) -> dict:
    out = {
        "name": p["name"],
        "type": p["type"],
        "required": bool(p.get("required")),
        "label": i18n(p["label"], p.get("zh")),
        "human_description": i18n(p["help"]),
        "llm_description": p["help"],
        "form": "llm",
    }
    if p.get("options"):
        out["options"] = [{"value": v, "label": i18n(en, zh)} for v, en, zh in p["options"]]
    if "default" in p:
        out["default"] = p["default"]
    if p.get("type") == "number" and p["name"] == "limit":
        out["min"] = 1
    return out


def tool_yaml(op: dict) -> dict:
    llm = op["description"] + (LINKEDIN_NOTE if op.get("linkedin") else "")
    return {
        "identity": {"name": op["key"], "author": AUTHOR, "label": i18n(op["label"], op["zh"])},
        "description": {"human": i18n(op["description"], op["zh_description"]), "llm": llm},
        "parameters": [param_yaml(p) for p in op["params"]],
        "extra": {"python": {"source": f"tools/{op['key']}.py"}},
    }


def class_name(key: str) -> str:
    return "".join(part.capitalize() for part in key.split("_")) + "Tool"


TOOL_PY = '''from taplio_api import tool_base


class {cls}(tool_base.TaplioTool):
    operation_key = "{key}"
'''


def dump(data: dict) -> str:
    return yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=1000)


def main() -> None:
    tools_dir = ROOT / "tools"
    tools_dir.mkdir(exist_ok=True)
    keys = {op["key"] for op in OPERATIONS}
    for stale in tools_dir.glob("*"):
        if stale.suffix in (".yaml", ".py") and stale.stem not in keys and stale.name != "__init__.py":
            stale.unlink()
    for op in OPERATIONS:
        (tools_dir / f"{op['key']}.yaml").write_text(dump(tool_yaml(op)), encoding="utf-8")
        (tools_dir / f"{op['key']}.py").write_text(TOOL_PY.format(cls=class_name(op["key"]), key=op["key"]), encoding="utf-8")

    provider_path = ROOT / "provider" / "taplio.yaml"
    provider = yaml.safe_load(provider_path.read_text(encoding="utf-8"))
    provider["tools"] = [f"tools/{op['key']}.yaml" for op in OPERATIONS]
    provider_path.write_text(dump(provider), encoding="utf-8")
    print(f"Generated {len(OPERATIONS)} tools.")


if __name__ == "__main__":
    main()
