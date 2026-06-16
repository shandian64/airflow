# Licensed to the Apache Software Foundation (ASF) under one
# or more contributor license agreements.  See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership.  The ASF licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License.  You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied.  See the License for the
# specific language governing permissions and limitations
# under the License.

from __future__ import annotations

import importlib.util
from pathlib import Path
from types import SimpleNamespace

import pytest


def load_bootstrap_module():
    module_path = Path(__file__).resolve().parents[1] / "bootstrap.py"
    spec = importlib.util.spec_from_file_location("react_plugin_bootstrap", module_path)
    if spec is None or spec.loader is None:
        msg = f"Could not load bootstrap module from {module_path}"
        raise RuntimeError(msg)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


BOOTSTRAP = load_bootstrap_module()


def check(condition: bool, message: str) -> None:
    if not condition:
        pytest.fail(message)


def create_template(tmp_path: Path) -> Path:
    template_dir = tmp_path / "template"
    (template_dir / "src").mkdir(parents=True)
    (template_dir / "src" / "main.tsx").write_text(
        "export const name = '{{PROJECT_NAME}}';\n", encoding="utf-8"
    )

    rules_dir = template_dir / BOOTSTRAP.AI_AGENT_RULES_DIR
    rules_dir.mkdir()
    (rules_dir / "airflow-react-plugin.md").write_text("# Rules\n", encoding="utf-8")
    return template_dir


def test_copy_template_files_skips_ai_agent_rules_by_default(tmp_path: Path):
    template_dir = create_template(tmp_path)
    project_path = tmp_path / "project"

    BOOTSTRAP.copy_template_files(template_dir, project_path, "demo-plugin")

    check(
        (project_path / "src" / "main.tsx").read_text(encoding="utf-8")
        == "export const name = 'demo-plugin';\n",
        "project name template variable should be replaced",
    )
    check(not (project_path / BOOTSTRAP.AI_AGENT_RULES_DIR).exists(), "AI agent rules should be skipped")


def test_copy_template_files_can_include_ai_agent_rules(tmp_path: Path):
    template_dir = create_template(tmp_path)
    project_path = tmp_path / "project"

    BOOTSTRAP.copy_template_files(template_dir, project_path, "demo-plugin", include_ai_agent_rules=True)

    check(
        (project_path / BOOTSTRAP.AI_AGENT_RULES_DIR / "airflow-react-plugin.md").is_file(),
        "AI agent rules should be copied",
    )


def test_should_include_ai_agent_rules_uses_explicit_flags():
    check(
        BOOTSTRAP.should_include_ai_agent_rules(
            SimpleNamespace(include_ai_agent_rules=True, no_ai_agent_rules=False)
        ),
        "include flag should opt in",
    )
    check(
        not BOOTSTRAP.should_include_ai_agent_rules(
            SimpleNamespace(include_ai_agent_rules=False, no_ai_agent_rules=True)
        ),
        "skip flag should opt out",
    )


def test_should_include_ai_agent_rules_prompts_interactive_user(monkeypatch):
    monkeypatch.setattr(BOOTSTRAP.sys, "stdin", SimpleNamespace(isatty=lambda: True))
    monkeypatch.setattr("builtins.input", lambda _: "yes")

    check(
        BOOTSTRAP.should_include_ai_agent_rules(
            SimpleNamespace(include_ai_agent_rules=False, no_ai_agent_rules=False)
        ),
        "interactive yes response should opt in",
    )


def test_should_include_ai_agent_rules_skips_noninteractive_user(monkeypatch):
    monkeypatch.setattr(BOOTSTRAP.sys, "stdin", SimpleNamespace(isatty=lambda: False))

    check(
        not BOOTSTRAP.should_include_ai_agent_rules(
            SimpleNamespace(include_ai_agent_rules=False, no_ai_agent_rules=False)
        ),
        "noninteractive default should skip AI agent rules",
    )
