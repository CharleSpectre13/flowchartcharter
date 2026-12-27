#!/usr/bin/env python3
"""Fail CI when bundled skill docs drift from engine constants.

Wave 1 contract: fitness.py DEFAULT_GAMMA must match the γ documented in
.grok/skills/flowchartcharter-engineering/SKILL.md. BudgetVector's separate
cost_penalty_gamma must match executive-comms-protocol.
"""
from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FITNESS = ROOT / "packages" / "core" / "flowchartcharter" / "fitness.py"
VECTORS = ROOT / "packages" / "core" / "flowchartcharter" / "extras" / "vectors.py"
ENGINEERING_SKILL = ROOT / ".grok" / "skills" / "flowchartcharter-engineering" / "SKILL.md"
COMMS_SKILL = ROOT / ".grok" / "skills" / "executive-comms-protocol" / "SKILL.md"


def _module_assign(path: Path, name: str) -> float:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == name:
                    if isinstance(node.value, ast.Constant) and isinstance(
                        node.value.value, (int, float)
                    ):
                        return float(node.value.value)
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            if node.target.id == name and isinstance(node.value, ast.Constant):
                return float(node.value.value)
    raise SystemExit(f"missing constant {name} in {path}")


def _class_default(path: Path, class_name: str, field: str) -> float:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name == class_name:
            for stmt in node.body:
                if isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
                    if stmt.target.id == field and isinstance(stmt.value, ast.Constant):
                        return float(stmt.value.value)
    raise SystemExit(f"missing {class_name}.{field} in {path}")


def _skill_gamma(path: Path) -> float:
    text = path.read_text(encoding="utf-8")
    match = re.search(r"γ\s*=\s*([0-9]*\.?[0-9]+)", text)
    if not match:
        raise SystemExit(f"no γ= constant found in {path}")
    return float(match.group(1))


def _skill_cost_penalty_gamma(path: Path) -> float:
    text = path.read_text(encoding="utf-8")
    match = re.search(r'"cost_penalty_gamma"\s*:\s*([0-9]*\.?[0-9]+)', text)
    if not match:
        raise SystemExit(f"no cost_penalty_gamma found in {path}")
    return float(match.group(1))


def main() -> int:
    code_gamma = _module_assign(FITNESS, "DEFAULT_GAMMA")
    skill_gamma = _skill_gamma(ENGINEERING_SKILL)
    code_budget_gamma = _class_default(VECTORS, "BudgetVector", "cost_penalty_gamma")
    skill_budget_gamma = _skill_cost_penalty_gamma(COMMS_SKILL)
    errors = []
    if code_gamma != skill_gamma:
        errors.append(
            f"fitness.py DEFAULT_GAMMA={code_gamma} != "
            f"flowchartcharter-engineering skill γ={skill_gamma}"
        )
    if code_budget_gamma != skill_budget_gamma:
        errors.append(
            f"BudgetVector.cost_penalty_gamma={code_budget_gamma} != "
            f"executive-comms-protocol skill {skill_budget_gamma}"
        )
    if errors:
        print("SKILL_CODE_CONTRACT_FAILED")
        for err in errors:
            print(" -", err)
        return 1
    print(
        "SKILL_CODE_CONTRACT_OK",
        f"DEFAULT_GAMMA={code_gamma}",
        f"cost_penalty_gamma={code_budget_gamma}",
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
