"""Общие фикстуры тестов и подключение плагинов."""

pytest_plugins = [
    "tests.plugins.marker_plugin",
    "tests.plugins.allure_env",
    "tests.fixtures.api.core.core_fixtures",
    "tests.fixtures.api.auth_fixtures",
    "tests.fixtures.api.admin_fixtures",
    "tests.fixtures.api.account_fixtures",
    "tests.fixtures.api.credit_fixtures",
]
