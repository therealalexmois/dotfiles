# Flesch Reading Ease

Flesch Reading Ease оценивает длину предложений и число слогов на слово. Чем выше
оценка, тем легче текст по этой формуле. Сравнивай оценки текстов на одном языке
и учитывай, что несколько слов или одно предложение могут заметно сдвинуть
результат короткого фрагмента. Используй оценку как повод перечитать прозу.
Точность, полнота и понятность инструкции для конкретной аудитории проверяются
редакторским чтением. [Формулы и языки Textstat](https://pypi.org/project/textstat/0.7.13/#language-support)

## Установка

Нужны Python 3.10+ и доступ к публичным пакетам при установке. Укажи абсолютный
путь к `scripts/flesch-index` установленного скилла. Выбери путь для виртуального
окружения за пределами скилла. Команды для POSIX-совместимой оболочки запускаются
из любого каталога.

```sh
FLESCH_SCRIPTS=/absolute/path/to/authoring/scripts/flesch-index
FLESCH_ENV="$HOME/.venvs/authoring-flesch"

python3 -m venv "$FLESCH_ENV"
"$FLESCH_ENV/bin/python" -m pip install -r "$FLESCH_SCRIPTS/requirements.txt"
```

Для английских текстов один раз установи словарь произношений `cmudict`.
Это отдельный сетевой шаг. Сами команды анализа и построения отчета работают
локально. [Установка данных NLTK](https://www.nltk.org/data.html)

```sh
export NLTK_DATA="$FLESCH_ENV/nltk_data"
"$FLESCH_ENV/bin/python" -m nltk.downloader -d "$NLTK_DATA" cmudict
```

Если словарь установлен в нестандартный каталог, задай `NLTK_DATA` перед анализом.
Для русского текста достаточно установки пакетов.

## Один документ

```sh
"$FLESCH_ENV/bin/python" -B "$FLESCH_SCRIPTS/analyze.py" ./docs/guide.md --language ru
```

Команда выведет в stdout одну строку JSON с относительным путем, статусом,
языком, оценкой и счетчиками слов, предложений и слогов. Используй `--output`
для записи в файл. Входом может быть `.md`, `.markdown` или `.txt` в UTF-8.
Режим `--language auto` по умолчанию выбирает язык по преобладанию русских
или английских букв после очистки. Для текста с большим числом иноязычных
терминов укажи явно `--language ru` или `--language en`.

Для Markdown учитываются абзацы, в том числе в списках и цитатах. Разметка,
начальный YAML front matter, заголовки, блоки кода и HTML, таблицы и изображения
исключаются. Текст ссылки и термины вроде `state` внутри обратных кавычек
сохраняются. URL со схемой или с `www.`, а также inline-выражения с синтаксисом
вроде `handler()` исключаются. [Синтаксический анализ Markdown](https://markdown-it-py.readthedocs.io/en/latest/using.html)

## Каталог документов

Укажи каталог с нужными документами и существующий каталог для артефактов.
Команда обходит выбранное дерево рекурсивно, пропуская символические ссылки.
Выходные файлы по указанным путям заменяются при повторном запуске.

```sh
"$FLESCH_ENV/bin/python" -B "$FLESCH_SCRIPTS/report.py" ./docs \
  --language auto --jsonl /tmp/flesch-scores.jsonl --html /tmp/flesch-report.html
```

Открой HTML локально в браузере. На графике каждый документ с оценкой
представлен точкой. По горизонтали показано число слов, по вертикали оценка,
а в подсказке виден путь. HTML включает код графика для просмотра без сети.
[Экспорт HTML в Plotly](https://plotly.com/python/interactive-html-export/)

Можно сохранить только JSONL и построить HTML позже. Формат JSONL хранит каждый
объект на отдельной строке.

```sh
"$FLESCH_ENV/bin/python" -B "$FLESCH_SCRIPTS/analyze.py" ./docs --output /tmp/flesch-scores.jsonl
"$FLESCH_ENV/bin/python" -B "$FLESCH_SCRIPTS/visualize.py" /tmp/flesch-scores.jsonl \
  --output /tmp/flesch-report.html
```

Пустой текст, нераспознанный язык и текст без определимых слогов получают
`score: null` и статус `no_prose`, `language_unknown` или `no_syllables`.
HTML перечисляет такие документы с причиной. Если каталог пуст, файл
недоступен, словарь отсутствует или JSONL поврежден, соответствующая команда
завершается с ошибкой и диагностикой в stderr.
