"""Плагин pytest для записи метаданных окружения в отчёт Allure."""

import os
import platform
from pathlib import Path

import pytest


def _build_run_url() -> str | None:
    """Формирует URL текущего прогона в GitHub Actions.

    Returns:
        Строка с URL прогона или `None`, если переменные CI не заданы.
    """
    server = os.getenv("GITHUB_SERVER_URL")
    repo = os.getenv("GITHUB_REPOSITORY")
    run_id = os.getenv("GITHUB_RUN_ID")
    if server and repo and run_id:
        return f"{server}/{repo}/actions/runs/{run_id}"
    return None


def _build_commit_url() -> str | None:
    """Формирует URL коммита текущего прогона в GitHub Actions.

    Returns:
        Строка с URL коммита или `None`, если переменные CI не заданы.
    """
    server = os.getenv("GITHUB_SERVER_URL")
    repo = os.getenv("GITHUB_REPOSITORY")
    sha = os.getenv("GITHUB_SHA")
    if server and repo and sha:
        return f"{server}/{repo}/commit/{sha}"
    return None


def pytest_sessionfinish(session: pytest.Session) -> None:
    """Записывает метаданные окружения в `environment.properties` для Allure.

    Args:
        session: Текущая сессия pytest.
    """
    if hasattr(session.config, "workerinput"):
        return

    alluredir = session.config.getoption("--alluredir", default=None)
    if not alluredir:
        return

    results_dir = Path(alluredir)
    results_dir.mkdir(parents=True, exist_ok=True)

    env_data = {
        "Python Version": platform.python_version(),
        "OS": f"{platform.system()} {platform.release()}",
        "API Base URL": os.getenv("API__BASE_URL"),
        "Backend Transport": os.getenv("API__TRANSPORT"),
        "API Timeout": os.getenv("API__TIMEOUT"),
        "CI": "GitHub Actions" if os.getenv("GITHUB_ACTIONS") == "true" else "local",
        "Event": os.getenv("GITHUB_EVENT_NAME"),
        "Branch": os.getenv("GITHUB_HEAD_REF") or os.getenv("GITHUB_REF_NAME"),
        "Commit": _build_commit_url(),
        "Run URL": _build_run_url(),
    }

    lines = [f"{key}={value}" for key, value in env_data.items() if value]
    (results_dir / "environment.properties").write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8",
    )
