# Примеры выбора реализации в Python

- [Один параметр или две операции](#один-параметр-или-две-операции)
- [Несколько независимых дополнений письма](#несколько-независимых-дополнений-письма)
- [Данные с инвариантом](#данные-с-инвариантом)
- [Взаимоисключающие варианты и выбор алгоритма](#взаимоисключающие-варианты-и-выбор-алгоритма)
- [Долгий run и эксперимент](#долгий-run-и-эксперимент)
- [Источники и границы](#источники-и-границы)

Сопоставь пример с местом вызова и контрактом. Фрагменты независимы, Python 3.10+. Используй версию и стиль проекта.

## Один параметр или две операции

```python
def build_email(body: str, *, include_cancel_link: bool) -> str:
    return body + "\n/cancel" if include_cancel_link else body

def receipt(body: str, *, rollout: bool, cancellable: bool) -> str:
    return build_email(body, include_cancel_link=rollout and cancellable)
```

Внешний слой получил rollout от провайдера. Сборщик знает только решение о ссылке. Это уже Inversion of Decision. Проверяй право отмены повторно на сервере при самой отмене. Если вызывающий код сознательно просит разное действие, сравни send_now(message) и schedule(message, at) с send(message, later=True, at=...). Две функции могут использовать общую внутреннюю реализацию. Если вход описывает факт вроде is_paid, сам тип bool ничего не говорит о наличии флага.

## Несколько независимых дополнений письма

Для одного шаблона с неизменным порядком оставь прямые условия.

```python
def build_email(body: str, *, link: bool, footer: bool) -> str:
    if link:
        body += "\n/cancel"
    if footer:
        body += "\nSupport"
    return body
```

Перейди к композиции, если несколько шаблонов уже собирают одни преобразования в разном порядке. Сохрани план как tuple, чтобы повторное использование не исчерпало итератор.

```python
from collections.abc import Callable

Step = Callable[[str], str]

def build_email(body: str, steps: tuple[Step, ...]) -> str:
    for step in steps:
        body = step(body)
    return body

def add_link(body: str) -> str:
    return body + "\n/cancel"

def add_footer(body: str) -> str:
    return body + "\nSupport"

receipt_steps = (add_link, add_footer)
reminder_steps = (add_footer, add_link)
```

При десяти дополнениях оценивай нужные решения в месте сборки из контекста. Не переноси десять параметров в фабрику. Например, для однородных расширений с уже существующими правилами подойдёт упорядоченная последовательность пар функций.

```python
def compose(context, rules):
    return tuple(step for applies, step in rules if applies(context))
```

Проверь пустой набор, отдельные шаги и порядок совместных. Если флаг включает один готовый блок, добавь этот блок одной веткой. Если меняется только текст слотов шаблона, передай данные шаблона. Если шаги пишут в БД или отправляют письма, сделай порядок, транзакции и повтор явными. Не прячь их в общем цикле преобразования строк.

## Данные с инвариантом

Оставь две независимые настройки видимости в существующем DTO. Если несколько точек входа передают границы одного диапазона и неоднократно забывают проверять порядок, защити инвариант при создании значения. При наличии подходящей модели проекта используй её.

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Window:
    start: int
    end: int

    def __post_init__(self):
        if self.start >= self.end:
            raise ValueError("empty or reversed window")
```

## Взаимоисключающие варианты и выбор алгоритма

Для единичного вызова достаточно new(x) if enabled else old(x). Если в обеих ветках повторяется подготовка, проверка и сохранение, выбери функцию и вызови её внутри общего сценария. Следующий пример нужен, когда уже есть три режима с внешним строковым значением.

```python
from enum import Enum

class Mode(Enum):
    LEGACY = "legacy"
    FAST = "fast"
    EXACT = "exact"

def choose(raw: str, *, legacy, fast, exact):
    mode = Mode(raw)
    return {Mode.LEGACY: legacy, Mode.FAST: fast, Mode.EXACT: exact}[mode]
```

Передай функции, не результаты их вызова. Для неизвестного значения здесь возникает ValueError. Обработай его на границе согласно контракту. Если безопасен legacy, верни его и зарегистрируй причину. Если выбор затрагивает формат записи, проверь совместимость до любой записи. Для двух краткоживущих путей часто достаточно render = new_render if enabled else old_render. Если общему режиму соответствуют reader и writer, собери их вместе из одного решения. Не читай флаг отдельно для каждого.

## Долгий run и эксперимент

Для очереди с повторной доставкой зафиксируй вариант в существующем payload или состоянии run, если повтор обязан сохранить семантику. Различай старые задания без поля и неизвестный будущий вариант. Проверь переключение после enqueue, повтор после частичного эффекта и вывод старых воркеров. Если нужен оперативный запрет новых записей, проверь его у самой записи. Заранее определи допустимую задержку обновления и поведение при устаревшем кеше. Проверка не отменяет начатую операцию.

Для эксперимента используй согласованную единицу распределения, например tenant_id. Не применяй встроенный hash(str) для стабильного распределения между процессами. Проверь, когда SDK регистрирует экспозицию, чтобы раннее чтение флага не считалось фактическим показом без оснований.

## Источники и границы

- [Pete Hodgson, Feature Toggles, martinfowler.com](https://martinfowler.com/articles/feature-toggles.html) — категории, Toggle Point, Inversion of Decision, Strategy.
- [Martin Fowler, Flag Argument](https://martinfowler.com/bliki/FlagArgument.html) — намерение вызывающего кода и исключения для bool.
- [Unleash, best practices](https://docs.getunleash.io/guides/feature-flag-best-practices) — согласованность и удаление флагов.
- [OpenFeature Python](https://openfeature.dev/docs/reference/sdks/server/python/) — готовность, контекст, типизированная оценка.
- [LaunchDarkly Python](https://launchdarkly.com/docs/sdk/server-side/python) — жизненный цикл клиента и fork.
- [LaunchDarkly, testing](https://launchdarkly.com/docs/guides/flags/testing-code) — выбор конфигураций для тестов.

Примеры выше — адаптация для Python. При зависимости вывода от SDK сверь документацию версии из lock-файла.
