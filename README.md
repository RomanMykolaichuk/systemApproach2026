# Digital Research Lab — цифрова лабораторія аспіранта

Навчальний проєкт з дисципліни «Застосування сучасних інформаційних технологій у науковій діяльності», тема 2, заняття 1. Для аспірантів гуманітарних і технічних спеціальностей.

**Мета:** показати перехід від системного дослідницького питання до формальної моделі, відтворюваного експерименту та інтерактивного вебінструмента.

## Дослідницький кейс

Система опрацювання наукових джерел: відбір → аналіз → узагальнення. Перед кожною підсистемою накопичується черга. Досліджуємо, чому локальне збільшення продуктивності не завжди покращує загальний результат.

```mermaid
flowchart LR
    A["Надходження джерел"] --> Q1["Черга 1"]
    Q1 --> S1["Відбір"]
    S1 --> Q2["Черга 2"]
    Q2 --> S2["Аналіз"]
    S2 --> Q3["Черга 3"]
    Q3 --> S3["Узагальнення"]
    S3 --> R["Опрацьовані джерела"]
```

[Паспорт дослідження та математична модель](research.md)

## Стек і принципи

Python, FastAPI, HTML, CSS, JavaScript, Fetch API, Chart.js, Markdown, Mermaid. Без PostgreSQL, Docker та React. Усі розрахунки на сервері, без спільного змінного стану користувачів. Один порт 8000, відносні URL API, український адаптивний інтерфейс. Використовуємо лише синтетичні параметри.

## План спринтів

| Спринт | Результат | Стан |
|---|---|---|
| 1 | Постановка, документація, залежності | Завершено |
| 2 | Python-модель, експерименти, pytest | Завершено |
| 3 | FastAPI та REST API | Завершено |
| 4 | Інтерактивний сайт | Заплановано |
| 5 | Фінальна перевірка, VS Code, Port Forwarding | Заплановано |

## Підготовка середовища (Windows PowerShell)

```powershell
git clone https://github.com/RomanMykolaichuk/systemApproach2026.git
cd systemApproach2026
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
code .
```

Стан спринту 3: готові Python-модель, REST API та стартова сторінка. Повний вебінтерфейс — у спринті 4.

## Запуск експериментів і тестів

```powershell
git pull
.\.venv\Scripts\python.exe experiments.py
.\.venv\Scripts\python.exe -m pytest -q
```

`model.py`: `simulate(days, arrivals, c1, c2, c3)` повертає JSON-сумісний словник, зокрема `received`, `processed`, `q1`–`q3`, `completion_percent`, `resource`, `history` (стан за кожен день), `bottlenecks` (номери підсистем) та `arrival_limited` (надходження не перевищує мінімум потужностей).

`experiments.py`: `run_scenarios()`, `run_experiments()` (729 записів без історії), `optimize(budget)` (усі оптимальні конфігурації за C ≤ budget), `budget_curve()` (максимум для кожного бюджету 12–36). Умови серійних експериментів: 10 днів, 12 джерел/день.

Контроль: A–E — 50, 50, 70, 80, 120; бюджет 24 — 80 джерел, (8, 8, 8).

Модель демонстраційна: не оцінює якість наукового аналізу, не містить реальних даних і не є заявою про наукову новизну.

## Запуск вебсервера (Windows PowerShell)

```powershell
git pull
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn main:app --port 8000
```

З активованим середовищем: `python -m uvicorn main:app --port 8000`.

- Головна сторінка: http://127.0.0.1:8000/
- Swagger UI: http://127.0.0.1:8000/docs
- OpenAPI: http://127.0.0.1:8000/openapi.json

### Контракт API

| Метод | Маршрут | Відповідь |
|---|---|---|
| GET | /api/health | status: ok |
| POST | /api/simulate | Результат simulate з history |
| GET | /api/scenarios | Масив п'яти сценаріїв A–E |
| GET | /api/experiments | count, configurations (729), budget_curve |
| GET | /api/optimize?budget=24 | budget, max_processed, feasible_count, optimal_configurations |

POST /api/simulate приймає JSON:

```json
{"days":10,"arrivals":12,"c1":8,"c2":5,"c3":7}
```

Результат: processed = 50, received = 120, q1 = 40, q2 = 30, q3 = 0. Некоректні типи, пропущені або зайві поля, значення поза межами (days 1–30, arrivals і c1–c3 1–20) повертають HTTP 422. Бюджет: ціле число 12–36, за замовчуванням 24. За бюджетів з кількома максимумами повертаються всі оптимальні конфігурації.

Статичні файли роздаються за /static; маршрут / повертає static/index.html. API-запити мають бути відносними. Сервер не зберігає спільний змінний стан, не приймає файлів і не виконує довільний код. Використовуйте лише синтетичні параметри. Swagger UI за замовчуванням завантажує ресурси з CDN; OpenAPI JSON доступний локально.

Перевірки спринту 3: 44 тести пройшли в локальному середовищі, Uvicorn запущено на 127.0.0.1:8000 і перевірено HTTP-відповіді. Відображення Swagger у браузері, Windows-оточення та зовнішній тунель VS Code ще не перевірені.
