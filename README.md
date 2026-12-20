# test_bank_aqa

![Python 3.12+](https://img.shields.io/badge/Python_3.12%2B-3776AB?logo=python&logoColor=white)
![uv managed](https://img.shields.io/badge/uv-managed-F5A2B9?logo=uv&logoColor=black)
![pytest 9.2](https://img.shields.io/badge/pytest_9.2-0A9EDC?logo=pytest&logoColor=white)
![httpx 0.28.1](https://img.shields.io/badge/httpx_0.28.1-2496C9)
![pydantic 2.14.4](https://img.shields.io/badge/pydantic_2.14.4-E92063)
![dishka 1.10.1](https://img.shields.io/badge/dishka_1.10.1-blue)
![faker 40.63.0](https://img.shields.io/badge/faker_40.63.0-yellow)
![Allure 2.16.2](https://img.shields.io/badge/Allure_2.16.2-E74A58)
![ruff 0.17.6](https://img.shields.io/badge/ruff_0.17.6-D7FF64?logo=ruff&logoColor=black)
![mypy 2.4.1](https://img.shields.io/badge/mypy_2.4.1-blue)
![pre-commit](https://img.shields.io/badge/pre--commit-FAB040?logo=pre-commit&logoColor=white)

[Allure-отчёт](https://JohnyBlacksad.github.io/test_bank_aqa/)

Автотесты API банковского бэкенда: сквозные бизнес-сценарии на pytest против **живого** бэкенда,
с внедрением зависимостей на dishka, строгой типизацией и Allure-отчётами.

Тесты кодируют **фактическое** поведение бэкенда. Расхождения со Swagger вынесены в
[таблицу контрактных расхождений](#таблица-расхождений-контрактности) и не «починены» молча в тестах.

## Стек

| Слой | Технологии |
| --- | --- |
| Запуск тестов | pytest 9.2, pytest-asyncio (`strict`), pytest-subtests, pytest-xdist |
| Транспорт | httpx |
| Модели и конфиг | pydantic v2, pydantic-settings |
| DI | dishka |
| Тестовые данные | faker |
| Отчёты | allure-pytest |
| Линтеры и типы | ruff, mypy (`strict`) |
| Задачи и хуки | poethepoet, pre-commit |
| Окружение | uv, Python ≥ 3.12 |

## Быстрый старт

```bash
uv sync                      # зависимости + dev-группа
cp .env.example .env         # затем заполнить значения
uv run poe check             # линтеры и типы
uv run poe test-all          # тесты: параллельно + изолированно
uv run poe allure            # отчёт из allure-results
```

Бэкенд должен быть поднят и доступен по `API__BASE_URL`. В CI поднимается сервис
`clausmerderet/bank_api:latest` на порту `4111`.

## Конфигурация

Все настройки читаются из `.env` через `ApiSettings` (`src/api/platform/config.py`) с префиксом `API__`.

| Переменная | Поле | Обязательно | По умолчанию |
| --- | --- | --- | --- |
| `API__BASE_URL` | `base_url` | да | — |
| `API__TIMEOUT` | `timeout` | да | — |
| `API__TRANSPORT` | `transport` | да | — |
| `API__BACKEND_ADMIN_USERNAME` | `backend_admin_username` | да | — |
| `API__BACKEND_ADMIN_PASSWORD` | `backend_admin_password` (`SecretStr`) | да | — |
| `API__TRACE_HEADER_NAME` | `trace_header_name` | нет | `X-Request-Id` |
| `API__LOG_LEVEL` | `log_level` | нет | `INFO` |
| `API__LOG_BODY_LIMIT` | `log_body_limit` | нет | `10000` |

Пароль администратора — `SecretStr`, в логах маскируется. В CI берутся из секретов
`BACKEND_ADMIN_USERNAME` / `BACKEND_ADMIN_PASSWORD`.

## Команды

| Команда | Что делает |
| --- | --- |
| `uv run poe check` | `ruff check` + `ruff format --check` + `mypy` — обязательный прогон перед пушем |
| `uv run poe test-parallel` | `pytest -n auto -m "not destructive"` — основной прогон |
| `uv run poe test-isolated` | `pytest -n 0 -m destructive` — изолированный прогон деструктивных тестов |
| `uv run poe test-all` | `test-parallel` + `test-isolated` последовательно |
| `uv run poe test-smoke` / `test-regress` | по маркерам уровня |
| `uv run poe test-admin` / `test-auth` / `test-accounts` / `test-credit` | по домену |
| `uv run poe tests-collection` | `--collect-only`, проверка сбора без выполнения |
| `uv run poe allure` | `allure serve allure-results` |

> **Важно:** не запускай сырой `pytest -q`. Тест `test_delete_all_users` помечен
> `destructive` и мутирует глобальное состояние БД; в общем прогоне он пойдёт параллельно
> с остальными и уронит их. Используй `poe test-parallel` (исключает `destructive`) и
> `poe test-isolated` (`-n 0`, только `destructive`).

## Архитектура

`src/` — тестируемая обёртка над API в гексагональном стиле, `tests/` — сама платформа тестов.

```
src/api/
  application/       фасады: AdminFacade, UserFacade — единственная точка входа для тестов
  domain/models/     Pydantic-DTO запросов и ответов
  domain/ports/      контракты адаптеров
  domain/framework_error/  доменные ошибки (DomainError)
  infrastructure/http/     httpx-клиент, адаптеры, трейсинг, transport_core
  platform/config.py       ApiSettings из .env
  registries/        эндпоинты, роли, типы транзакций
src/di_container/    провайдеры DI (ADMIN_COMPONENT, USER_COMPONENT)

tests/
  assertions/        слой проверок (см. ниже)
  fixtures/api/      фикстуры по доменам + core-фикстуры
  plugins/           marker_plugin (регистрация маркеров), allure_env (метаданные прогона)
  registries/        ошибки, лимиты, маркеры, Allure-лейблы, шаблоны сообщений
  tests_api/         сами тесты
  utils/             генераторы данных и очистка пользователей
  types.py           Violation, состояния (ActiveCredit, FundedAccounts), типы проверок
```

Фасады — единственная точка входа: тесты не обращаются к HTTP-клиенту напрямую.
`AdminFacade` и `UserFacade` получают **разные** DI-компоненты и разные `HttpBaseClient`,
поэтому токены админа и пользователя не пересекаются.

## Слой проверок

Проверки вынесены в `tests/assertions/` и построены поверх pytest-subtests: каждая проверка —
отдельный подтест, поэтому провал одной не скрывает остальные.

| Модуль | Ответственность |
| --- | --- |
| `base_assertions.py` | базовые проверки и подключение `StepRunner` (скачки шагов в Allure) |
| `core/primitives.py` | примитивы: равенство, диапазоны, типы, подстроки |
| `core/collections.py` | коллекции: подмножество, длина, предикат, отсутствие элемента |
| `core/models.py` | сравнение полей моделей, дифф с маркером `[НЕТ ПОЛЯ]` |
| `transport/response.py` | код ответа, ошибки банка, тело |
| `domain/*_assertions.py` | доменные проверки: счета, кредиты, пользователи, админ |

Провалы оформляются через шаблоны из `registries/assertion_template.py` — сообщения
единообразны, к данным прикладываются вложения Allure (ожидаемый JSON, фактический JSON, дифф).

## Реестры

Ошибки и лимиты хранятся декларативно, тесты ссылаются на константы, а не на «магические» строки.

- **`registries/errors/`** — ошибки по **доменам** (`auth`, `accounts`, `credit`, `admin`),
  каждая несёт ожидаемый код ответа и текст. Ошибка принадлежит реестру домена эндпоинта,
  а не её HTTP-статусу: `401` на админ-эндпоинте — это `AdminErrors`, а не `AuthErrors`.
  Сравнение текста — по подстроке (`has_error` → `contains_text`), поэтому динамические
  сообщения бэкенда не ломают проверки.
- **`registries/limits.py`** — лимиты домена (`BankLimits`). Границы проверяются как
  `min - 1` / `max + 1`, чтобы тест покрывал обе стороны границы.
- **`registries/markers/`** — маркеры с описаниями, регистрируемые плагином
  (`marker_plugin`); при конфликте имён pytest падает на старте, а не тихо переопределяет.
- **`registries/allure_registries/`** — лейблы `suite` / `feature` / `story`.

## Покрытие

49 тест-функций → **52** выполненных кейса (параметризация ролей в AUTH и ADMIN).

| Файл | Функций | Область |
| --- | --- | --- |
| `test_credit_smoke.py` | 10 | заявка, погашение, лимиты сумм и сроков, истории |
| `test_accounts.py` | 8 | создание счёта, пополнение, переводы, история операций |
| `test_credit_negative.py` | 7 | доступ, нехватка средств, повторное погашение, активный кредит |
| `test_auth_negative.py` | 6 | пустые поля, регистр логина, вход после удаления |
| `test_admin.py` | 6 | создание и список пользователей, каскадное удаление |
| `test_accounts_negative.py` | 4 | границы сумм, перевод самому себе, чужой счёт |
| `test_account_smoke.py` | 3 | сквозной позитивный путь счёта |
| `test_admin_negative.py` | 3 | доступ к админ-эндпоинтам под кредами юзера |
| `test_auth.py` | 2 | успешный вход и сохранение роли |

Каждому тесту присвоен уровень важности Allure — провалы в отчёте сортируются по реальному
влиянию, а не выглядят равнозначными:

| Уровень | Кейсов | Что попадает |
| --- | --- | --- |
| `BLOCKER` | 3 | сквозные сценарии, падение которых ломает продукт |
| `CRITICAL` | 18 | денежные операции и **всё** разграничение доступа |
| `NORMAL` | 23 | границы лимитов, целостность историй, список и удаление |
| `MINOR` | 5 | детали валидации входных данных |

## Таблица расхождений контрактности

Расхождения между документацией (Swagger) и фактическим поведением бэкенда.
Контракт проверяется отдельными сьютами, бизнес-логика тестируется по фактическому поведению,
поэтому тесты кодируют колонку «По факту».

| № | Область | По контракту | По факту | Обработка в тестах |
|---|---|---|---|---|
| 1 | `POST /credit` — DTO ответа | поле `accountId` | поле `id` | `CreateCreditResponseSchema` описывает фактическое поле |
| 2 | `GET /users` под кредами юзера | `403 Forbidden: Admin access required` | `401` с тем же текстом | `AdminErrors.ADMIN_ACCESS_REQUIRED` с фактическим `401` |
| 3 | `POST /users` под кредами юзера | `403 Forbidden: Admin access required` | `401` с тем же текстом | `AdminErrors.ADMIN_ACCESS_REQUIRED` с фактическим `401` |
| 4 | `DELETE /users/{id}` под кредами юзера | `403 Forbidden: Admin access required` | `401` с тем же текстом | `AdminErrors.ADMIN_ACCESS_REQUIRED` с фактическим `401` |

## Особенности поведения

- `DELETE /users/{id}` под кредами юзера с несуществующим id возвращает `404 User not found`
  вместо ошибки доступа: бэкенд сначала ищет пользователя, затем сверяет роль. Доступ закрыт,
  но по коду ответа различимы «юзера нет» и «нет прав».
- Сообщение о нехватке средств динамическое: `Insufficient funds. Current balance: 0.00, required: 5000.00`.
  Реестр хранит статичный префикс `Insufficient funds`, проверка идёт как подстрока.
- Логин **чувствителен к регистру**: username в верхнем регистре даёт `401 Invalid credentials`,
  пробелы вокруг значения не обрезаются — тоже `401`, а не `400`.
- Пустые `username` и `password` одновременно дают `400`, причём `username` валидируется первым.
- Повторный вход тем же пользователем возвращает тот же токен — намеренно **не** проверяется:
  это деталь реализации, а не контракт.

## CI

`.github/workflows/ci.yml`, ветки `main` и `JohnyBlacksadBDD`:

- **check** — `uv sync --frozen` + `uv run poe check`;
- **tests** — поднимает бэкенд как service (`clausmerderet/bank_api:latest`, порт `4111`),
  гоняет `uv run poe test-all`, затем собирает Allure-отчёт с историей прогонов
  и публикует его в GitHub Pages (`gh-pages`).

Локально перед пушем достаточно `uv run poe check` и `uv run poe test-all`.

Отчёт публикуется в GitHub Pages и обновляется каждым прогоном:
**<https://JohnyBlacksad.github.io/test_bank_aqa/>**

Корневой URL ведёт на последний прогон (мета-редирект на версионированный каталог отчёта),
поэтому ссылку можно не менять — она всегда показывает свежий результат. История прогонов
хранится в той же ветке `gh-pages`, `keep_reports: 20`.

## Pre-commit

`detect-private-key` и `end-of-file-fixer` (внешние хуки) + `ruff check --fix` и `ruff format`
через `uv run`. Хуки правят файлы на месте — после коммита проверяй `git status`:
`end-of-file-fixer` может дописать перевод строки и потребовать второй коммит.
