# productHeroes Skills & Unit-Economics System

Система скилов, субагентов и **универсального движка юнит-экономики**, построенная
из транскрибации курса Ильи Красинского productHeroes
(«[PHs26] Испытание 0. Как считать AMPPU, AMPU и делать выводы о сходимости
экономики»). Сделано ровно то, о чём в самом документе просит Красинский:
прогнать транскрибацию через агента со скилами, построить
**причинно-следственный граф** и собрать базу стандартов и скилов.

## Что внутри

```
.claude/
  skills/
    course-distiller/      # транскрибация → база тезисов/навыков/фреймворков
    causal-mermaid/        # причинно-следственный граф (Mermaid) + рендер
    hypothesis-falsifier/  # фальсификация гипотез (научный метод)
    orchestrator/          # менеджер-оркестратор + ВСЕ 12 стадий пайплайна
  agents/                  # команда из 9 именованных субагентов (см. ниже)
knowledge-base/
  00-master-theses.md      # тезисы (T), навыки (S), фреймворки (F), инструменты
  glossary/glossary.md     # метрики + синонимы (индустрия = 100–500 названий)
  frameworks/              # unit-economics-skeleton, falsification, cognitive-biases
  standards/               # стандарты в едином формате
diagrams/
  causal-graph.mmd/.svg/.png   # граф причинно-следственных связей курса
src/unit_economics/        # УНИВЕРСАЛЬНЫЙ движок (для всех клиентов)
tests/                     # 32 теста, 99% покрытия (engine 100%)
examples/                  # 3 готовых кейса (подписка / e-com / роутеры)
scripts/                   # extract_docx.py, render_mermaid.sh (+ puppeteer cfg)
docs/                      # 01 ожидания → 05 таблица фальсификаций → 06 верификация → 07 лог
```

## Команда субагентов (оркестратор → исполнители)

| Имя | Роль |
|-----|------|
| **Maestro** | менеджер-оркестратор: декомпозиция, постановка задач, gate-ревью |
| **Skriba** | дистилляция транскрибаций в базу знаний |
| **Grafit** | причинно-следственные Mermaid-графы |
| **Popper** | фальсификация гипотез и заявления «всё готово» |
| **Forge** | разработка универсального кода + тесты, rework |
| **Argus** | QA-ревью: тесты, edge-кейсы, кросс-чеки |
| **Lint** | code-review: корректность, переиспользование, без легаси |
| **Aura** | design/UX-ревью артефактов и документации |
| **Pulse** | проверка гипотез на метриках/фидбеке, outcome & gain |

## Универсальный движок: как пользоваться (owner activation)

```bash
# любой бизнес-модель задаётся JSON-спецификацией (см. examples/)
PYTHONPATH=src python3 -m unit_economics.cli examples/subscription_yandex_music.json
```

Пример вывода (кейс Я.Музыки из курса):
```
AMPPU (lifetime): 60.0000
  channel 'paid':    AMPU=-19.4000  marketing_converges=False
  channel 'organic': AMPU=1.8000    marketing_converges=True
blended AMPU: -12.3333   cross-checks pass: True   OVERALL CONVERGES: False
```

Программно:
```python
import sys; sys.path.insert(0, "src")
from unit_economics import BusinessModel, Channel, analyze
m = BusinessModel(avp=200, n=1, margin=0.30)        # AMPPU = 60
r = analyze(m, [Channel("paid", users=100_000, cpu=20, c1=0.01)])
print(r.summary())                                   # три критерия сходимости + кросс-чеки
```

### Что считает движок
- **AMPPU** = `cm_per_sale × n − cogs_first` (cm = `avp×margin` или `avp−cogs`)
- **AMPU** = `C1 × AMPPU − CPU`; **Profit** = `users × AMPU`
- **CAC** = `CPU / C1` — помечен как **производная** метрика (не базовая)
- **3 критерия сходимости**: клиент / маркетинг / финансы
- **3 кассовых разрыва** и **break-even purchase**
- **Кросс-чеки** (каждая величина двумя способами → дельта = 0) — как assert'ы

## Запуск тестов и рендера
```bash
python3 -m pytest -q --cov=src/unit_economics            # 32 passed, 99%
bash scripts/render_mermaid.sh diagrams/causal-graph.mmd  # SVG+PNG (mmdc / Kroki)
python3 scripts/extract_docx.py file.docx                 # извлечь текст из .docx
```

## Установленные инструменты
- `@mermaid-js/mermaid-cli` (`mmdc` 11.15.0) — рендер графов (глобально).
- `pytest`, `pytest-cov` — тесты и покрытие.

## Документы процесса (читать по порядку)
1. [`docs/01-initial-expectations.md`](docs/01-initial-expectations.md) — мои априорные гипотезы.
2. [`docs/02-falsification-table.md`](docs/02-falsification-table.md) — таблица гепов и фальсификаций.
3. [`docs/03-verification-report.md`](docs/03-verification-report.md) — фальсификация «всё исправлено».
4. [`docs/04-orchestration-log.md`](docs/04-orchestration-log.md) — доска оркестратора по 12 стадиям.

Глоссарий метрик и синонимов: [`knowledge-base/glossary/glossary.md`](knowledge-base/glossary/glossary.md).
