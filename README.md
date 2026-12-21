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
| `uv run poe test-parallel` | очистка `allure-results` + `pytest -n auto -m "not destructive"` — основной прогон |
| `uv run poe test-isolated` | очистка `allure-results` + `pytest -n 0 -m destructive` — изолированный прогон деструктивных тестов |
| `uv run poe test-all` | очистка один раз + `test-parallel` + `test-isolated` последовательно |
| `uv run poe test-smoke` / `test-regress` | по маркерам уровня |
| `uv run poe test-admin` / `test-auth` / `test-accounts` / `test-credit` | по домену |
| `uv run poe tests-collection` | `--collect-only`, проверка сбора без выполнения |
| `uv run poe clean-allure` | удаляет каталог `allure-results`; историю прогонов не затрагивает |
| `uv run poe allure` | `allure serve allure-results` |

> **Очистка результатов.** Каждая задача `test-*` начинается с `clean-allure`, поэтому в
> отчёте остаётся только текущий прогон. Очистка идёт один раз на всю цепочку: в `test-all`
> второй прогон не стирает результаты первого. Каталог `allure-results` — не история прогонов:
> та живёт в ветке `gh-pages` и подтягивается как `allure-history`, её очистка не ломает.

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

### Принципы

**SSOT — единственный источник истины.** Значение живёт в одном месте и больше нигде не дублируется:

| Что | Где живёт | Кто читает |
| --- | --- | --- |
| Пути эндпоинтов | `src/api/registries/http_api_endpoints.py` | адаптеры |
| Типы транзакций | `src/api/registries/transaction_types.py` | проверки истории |
| Роли пользователей | `src/api/registries/user_role_dto.py` | генераторы, фикстуры |
| Границы значений | `tests/registries/limits.py` | генераторы, негативные тесты |
| Тексты ошибок и HTTP-коды | `tests/registries/errors/*` | проверки ответов |
| Схемы запросов и ответов | `src/api/domain/models/*` | порты, адаптеры, фасады |

Следствие: в тестах нет литералов вроде `"deposit"` или `403` — только константы из реестров.
Изменилось правило на бэкенде — правится одна точка, генераторы и проверки подхватывают её сами.

**DDD — направление зависимостей.** Слои знают только о слоях внутри себя:

```
tests/ ──▶ application (фасады) ──▶ domain (порты + модели)
                     ▲                    ▲
     infrastructure ─┴────────────────────┘
```

- `domain` не знает ни про HTTP, ни про pytest — только `Protocol`-контракты и pydantic-схемы.
- `infrastructure` реализует контракты домена и владеет `httpx`, трассировкой и валидацией тел.
- `application` оркестрирует порты и оформляет обращения как шаги Allure.
- `platform` — только конфигурация из окружения.

**Ports & Adapters (гексагональная схема).** Порт — это `Protocol`, то есть структурная типизация:
адаптер не наследуется явно, связь с портом объявляется в DI через
`provide(HttpCreditAdapter, provides=CreditPort)`. Один порт можно реализовать разными
адаптерами (HTTP-клиент и заглушка) без изменений в домене.

**Facade — единая точка входа и два режима ответа.** Тесты не видят ни портов, ни адаптеров.
Фасад даёт шаг Allure на каждое обращение и режим через `strict`:

| Вызов | Возвращает | Когда использовать |
| --- | --- | --- |
| `strict=True` (по умолчанию) | DTO через `unwrap()`; при неуспехе — `DomainError` | позитивные сценарии |
| `strict=False` | `ResponseWrapper` целиком: `is_success`, `error_message`, метаданные | негативные сценарии, где ошибка ожидаема |

**Транспорт как граница.** Тело ответа всегда проходит через `_wrap_response` и становится
`ResponseWrapper` с метаданными и временем выполнения. Тесты не работают с сырым HTTP-ответом —
только с DTO либо обёрткой.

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
единообразны. Сравнение моделей дополнительно прикладывает к Allure ожидаемый JSON,
фактический JSON и дифф полей.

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

## Как добавить новое

### Новый эндпоинт — сквозной пример

Добавим «получение баланса счёта». Изменений ровно шесть, каждое — в своём слое.

**1. DTO** — `src/api/domain/models/accounts_schema.py`. Наследник `BaseSchema` даёт
иммутабельность и camelCase-алиасы, поэтому поля пишутся в snake_case:

```python
class AccountBalanceResponseSchema(BaseSchema):
    """Схема DTO для ответа с балансом счёта.

    Attributes:
        account_id: ID счёта.
        balance: Текущий баланс.
    """

    account_id: int
    balance: JsonDecimal
```

**2. Эндпоинт** — `src/api/registries/http_api_endpoints.py`. Путь без ведущего слэша,
параметры в фигурных скобках (базовый URL подставляет `httpx`):

```python
BALANCE = "account/balance/{account_id}"
```

**3. Порт** — `src/api/domain/ports/accounts_port.py`. Контракт не знает про HTTP:

```python
async def get_account_balance(
    self,
    account_id: int,
) -> ResponseWrapper[AccountBalanceResponseSchema]:
    """Возвращает баланс счёта.

    Args:
        account_id: ID банковского счета.

    Returns:
        ResponseWrapper[AccountBalanceResponseSchema]: Обёртка с балансом в поле `data`.
    """
    ...
```

**4. Адаптер** — `src/api/infrastructure/http/adapters/accounts_adapter.py`. Схема ответа
объявляется один раз как `ClassVar[TypeAdapter[...]]`, путь форматируется через `.format()`:

```python
_BALANCE: ClassVar[TypeAdapter[AccountBalanceResponseSchema]] = TypeAdapter(AccountBalanceResponseSchema)


async def get_account_balance(self, account_id: int) -> ResponseWrapper[AccountBalanceResponseSchema]:
    """Отправляет запрос на получение баланса счёта."""
    return await self._http.get(AccountEndpoints.BALANCE.format(account_id=account_id), self._BALANCE)
```

Адаптер не наследуется от порта — связь объявляется в DI через `provides=`.

**5. DI** — `src/di_container/api_provider.py`. Адаптер регистрируется в нужном компоненте:

```python
class UserProvider(HttpProvider):
    accounts_port = provide(HttpAccountsAdapter, scope=Scope.REQUEST, provides=AccountsPort)
```

**6. Фасад** — `src/api/application/user_facade.py`. Пары `@overload` задают два режима
возврата, `allure.step` даёт шаг в отчёте:

```python
with allure.step(f"Запрос на баланс счёта: ID={account_id}"):
    response = await self._account_port.get_account_balance(account_id)
    return response.unwrap() if strict else response
```

Дальше — фикстура и тест. Порядок слоёв важен: DTO → реестр → порт → адаптер → DI → фасад.
Mypy поймает несоответствие контракта на шагах 4–6, не запуская тесты против живого бэкенда.

### Новый домен — порт, адаптер и фасад целиком

Если операция относится к новой предметной области:

1. Создать `src/api/domain/models/<domain>_schema.py` и `src/api/domain/ports/<domain>_port.py`.
2. Создать `src/api/infrastructure/http/adapters/<domain>_adapter.py` с конструктором
   `def __init__(self, http: HttpBaseClient) -> None`.
3. Завести новый компонент в `api_provider.py` — по образцу `ADMIN_COMPONENT` / `USER_COMPONENT`.
   Компоненты нужны, чтобы фасады разных ролей не делили один `HttpBaseClient` и не
   перезатирали друг другу Bearer-токен.
4. Подключить провайдер в `tests/di_container/container.py` — в `build_test_container()`.
5. Добавить фикстуру фасада в `tests/fixtures/api/`:

```python
@pytest_asyncio.fixture
async def credit_facade(dishka_request: AsyncContainer) -> CreditFacade:
    """Фасад кредитных операций."""
    return await dishka_request.get(CreditFacade, component=CREDIT_COMPONENT)
```

6. Зарегистрировать проверки в `tests/di_container/verification_provider.py` и добавить
   фикстуру-проверку в `tests/fixtures/api/core/core_fixtures.py`.

### Новый транспорт

`BaseTransport[RawResponseT]` (`src/api/infrastructure/transport_core/base_transport.py`) —
абстракция от конкретного HTTP-клиента. Наследник обязан реализовать `_wrap_response`:

```python
class MyTransport(BaseTransport[MyRawResponse]):
    async def _wrap_response[T](self, raw_response: MyRawResponse, adapter: TypeAdapter[T]) -> ResponseWrapper[T]:
        meta = ...  # TransportMetadata: статус-код и заголовки
        if not raw_response.is_success:
            return ResponseWrapper(data=None, is_success=False, error_message=..., metadata=meta)
        data = await self._validate_payload(raw_response.body, adapter)
        return ResponseWrapper(data=data, is_success=True, metadata=meta)
```

`_validate_payload` уже есть в базе: валидирует тело через `TypeAdapter` и превращает
`ValidationError` в `ResponseValidationError`. Замена транспорта — только замена поставщика
в `HttpProvider`; адаптеры и фасады при этом не меняются.

### Реестры: ошибки, лимиты, маркеры

**Ошибка банка** — `tests/registries/errors/<domain>.py`. Элемент несёт текст сообщения
и ожидаемый код состояния; подстановки делаются через `.format()`:

```python
class CreditErrors(BankError):
    """Ошибки заявок на кредит и их погашения."""

    AMOUNT_RANGE = ("Amount must be between {min} and {max}", HTTPStatus.BAD_REQUEST)
```

Использование — `CreditErrors.AMOUNT_RANGE.format(min=limits.min, max=limits.max)`.
Реестр выбирается по **домену эндпоинта**, а не по статусу: `401` на админ-эндпоинте —
это `AdminErrors`, а не `AuthErrors`.

**Лимит** — `tests/registries/limits.py`. Границы объявляются один раз и используются
и генераторами, и негативными тестами (`min - 1` / `max + 1`), чтобы тест покрывал обе
стороны границы:

```python
CREDIT_AMOUNT: ClassVar[LimitRange[Decimal]] = LimitRange(Decimal("5000"), Decimal("15000"))
```

**Маркер** — `tests/registries/markers/common_markers.py`. Элемент — пара
`(pytest-имя, описание)`; описание обязательно, его печатает `marker_plugin`:

```python
FAST = ("fast", "Быстрые тесты без поллинга и массовой генерации")
```

Конфликт имён падает на старте прогона, а не тихо переопределяет чужой маркер.

**Allure-лейблы** — `tests/registries/allure_registries/`: `AllureSuite`, `AllureFeature`,
`AllureStory` как `StrEnum`. Новый лейбл добавляется в соответствующий enum.

### Фикстуры: подготовка состояния

Фикстуры лежат в `tests/fixtures/api/` по доменам и возвращают либо данные, либо
кортеж-состояние с типом из `tests/types.py`:

| Фикстура | Что даёт | Тип возврата |
| --- | --- | --- |
| `authorized_user` | созданный и авторизованный пользователь + фасад | `AuthorizedUser` |
| `authorized_account` | пользователь + созданный счёт | `AuthorizedAccount` |
| `funded_accounts` | два пополненных счёта для переводов | `FundedAccounts` |
| `credit_account` | пользователь с ролью `CREDIT_USER` + счёт | `AuthorizedAccount` |
| `active_credit` | оформленный кредит с запросом и ответом | `ActiveCredit` |

Правила, которых держится весь слой фикстур:

- **Созданное удаляется в `finally`** через `cleanup_user` — очистка идемпотентна, `404`
  игнорируется, поэтому повторный прогон не падает.
- **Фасады берутся из контейнера запроса**: `await dishka_request.get(Facade, component=...)`.
  Сессия одна (`dishka`), запрос — отдельный на каждый тест (`dishka_request`), чтобы токен
  одного теста не протекал в другой.
- **Данные нарушений готовятся фикстурой** как список `Violation[value, error, message]`,
  а не литералами внутри теста.
- **Фикстура может читать параметр теста**: `getattr(request, "param", 5)` — так
  `payload_user_list` переиспользуется в параметризованных тестах.

### Как написать тест-кейс

Каркас класса — метки Allure уровня набора и маркеры через `@marks`:

```python
@allure.suite(AllureSuite.API)
@allure.feature(AllureFeature.CREDIT)
@marks(TestMarker.CREDIT, TestMarker.REGRESS, TestMarker.FAST)
class TestCreditSmoke:
    """Базовые позитивные сценарии кредитования."""
```

Каркас теста — метки уровня истории, заголовок, severity и докстринг:

```python
@allure.story(AllureStory.CREDIT_REQUEST)
@allure.title("Жизненный цикл кредита: заявка и полное погашение")
@allure.severity(allure.severity_level.BLOCKER)
@pytest.mark.asyncio
async def test_credit_lifecycle_request_and_repayment(
    self,
    credit_account: AuthorizedAccount,
    credit_amount: Decimal,
    credit_assertions: CreditAssertions,
) -> None:
    """Проверяет полный цикл кредита: заявка, погашение и запись в истории."""
```

Тело — три части: собрать запрос, вызвать фасад, проверить через слой assertions.
Проверки идут не через `assert`, а через методы assertions: каждый становится подтестом
pytest и шагом Allure, поэтому провал одной проверки не скрывает остальные.

**Позитив.** Фасад вызывается со значением `strict` по умолчанию (`True`) и отдаёт DTO;
проверка — доменным классом проверок:

```python
credit = await user_facade.create_credit(request)
credit_assertions.credit_created(actual=credit, expected_request=request)
```

**Негатив.** Фасад вызывается со `strict=False`, чтобы ошибка банка вернулась обёрткой,
а не исключением; проверка — через фабрику `response_assertions`:

```python
wrapper = await user_facade.create_credit(request, strict=False)
response_assertions(wrapper).has_error(CreditErrors.ROLE_REQUIRED)
```

Тип обёртки задаётся псевдонимом из `tests/types.py` (`CreditRequestAssertions`,
`DepositAssertions` и другие) — они уже привязаны к конкретной схеме ответа.

**Несколько нарушений в одном тесте.** Тест проходит по списку `Violation` подтестами:

```python
for violation in credit_amount_violation:
    with subtests.test(msg=f"сумма кредита={violation.value}"):
        wrapper = await user_facade.create_credit(request, strict=False)
        response_assertions(wrapper).has_error(violation.error, message=violation.message)
```

**Новая проверка для домена.** Метод добавляется в `tests/assertions/domain/<domain>_assertions.py`
и использует `self.primitives` / `self.collections` / `self.models`; провал оформляется через
шаблоны из `registries/assertion_template.py` и `self.runner.fail(...)`. Аргументы называются
`actual` / `expected_*` — это соглашение об именах, по которому сообщения проверок читаются
единообразно.

**Вложения в отчёт Allure.** Провал любой проверки прикладывает свои данные к отчёту:
`core/attachments.py` пишет «Ожидаемый JSON» и «Фактический JSON», а при расхождении — ещё
и «Дифф (ожидаемое против фактического)». Правила единообразные:

- есть ожидаемое значение — `runner.attach_comparison(expected, actual)` (сравнение словарей
  идёт по ключам, пропущенное поле помечается `[НЕТ ПОЛЯ]`);
- ожидаемого значения нет (границы диапазона, условия, типы) — `runner.attach_actual(actual)`;
- вложения прикладываются внутрь шага проверки, поэтому в отчёте они лежат под упавшим шагом,
  а не на уровне теста.

Модели Pydantic раскрываются через `model_dump(mode="json")`, так что в отчёт попадают
значения в том виде, в котором их вернул API.

**Деструктивные тесты.** Тест, мутирующий глобальное состояние БД (например,
`delete_all_users`), помечается `TestMarker.DESTRUCTIVE` и запускается только через
`poe test-isolated`, чтобы не ломать параллельный прогон.

### Чеклист перед PR

- Значения вынесены в реестры: в тестах нет «магических» строк и HTTP-кодов.
- Тесты работают только через фасады, без обращения к `HttpBaseClient`.
- У теста есть `suite` / `feature` / `story` / `title` / `severity` и докстринг.
- Проверки идут через слой assertions, а не через `assert`.
- Созданные сущности удаляются в `finally`.
- `uv run poe check`, `uv run poe test-parallel`, `uv run poe test-isolated` — зелёные.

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

Очистка `allure-results` в `test-all` безопасна для истории: история собирается из
`gh-pages` в отдельный каталог `allure-history`, а чистый `allure-results` даёт отчёт
только за текущий прогон.

Локально перед пушем достаточно `uv run poe check` и `uv run poe test-all`.

## Pre-commit

`detect-private-key` и `end-of-file-fixer` (внешние хуки) + `ruff check --fix` и `ruff format`
через `uv run`. Хуки правят файлы на месте — после коммита проверяй `git status`:
`end-of-file-fixer` может дописать перевод строки и потребовать второй коммит.
