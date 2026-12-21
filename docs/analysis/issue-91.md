# #91 · Геометрические объекты на странице FastAPI

[Задача](https://github.com/potionsnotusedlol/sub2pythonagent/issues/91) · [Уточнение в #77](https://github.com/potionsnotusedlol/sub2pythonagent/issues/77#issuecomment-7928444794) · [SPEC-020](../specs/SPEC-020_2026-12-10_ui_java-app-page_v1.0_draft.md)

## Данные для агента

```json
{
  "issue": 91,
  "pr": 131,
  "branch": "feature/91-java-app",
  "spec": "docs/specs/SPEC-020_2026-12-10_ui_java-app-page_v1.0_draft.md",
  "files": [
    "app/main.py", "app/geometry.py", "app/java_client.py",
    "app/templates/base.html", "app/templates/index.html",
    "app/templates/java_app.html", "app/static/css/geometry.css",
    "requirements.txt", "README.md"
  ],
  "related": [77, 106, 110, 144],
  "check_ids": ["91-1", "91-2", "91-3", "91-4", "91-5", "91-6"],
  "browser": true,
  "database": "sqlite"
}
```

## Что сверить до запуска

Проверить актуальные #77 и #144. В #131 взят без изменений
[app/java_client.py из 537da0c](https://github.com/potionsnotusedlol/sub2pythonagent/blob/537da0c0b52ec8a2670d999bdc86981b4af289f7/app/java_client.py).
При обновлении клиента оставить одну общую реализацию. Сопоставление полей
фигур сосредоточено в `app/geometry.py`. Схема в README предварительная.

## Сценарии для следующей разрешённой проверки

Запускать приложение только в Docker по CLAUDE.md. Сетевые адреса задаются
при старте. Использовать изолированное окружение, не менять рабочие данные.

- **91-1** — Без обеих переменных перейти из списка на `/java-app` и обратно. Видны четыре примера с явной пометкой.
- **91-2** — Задать `TODO_JAVA_COLLECTION_URL`. Для массива из README и для того же массива внутри `content` карточки должны совпасть. Проверить ID, параметры, рисунки и подписи.
- **91-3** — Передать неизвестный тип, отрицательный радиус и текст с HTML. Ожидается текст без исполнения разметки, для неверных размеров нет схемы.
- **91-4** — Сравнить пустой массив, недоступный сервер и неверный JSON. Не подменять эти состояния примерами. В ответе нет адреса API и технических подробностей ошибки.
- **91-5** — Только `TODO_JAVA_APP_URL` даёт iframe и ссылку. С обоими адресами видны карточки и ссылка. Проверить некорректный адрес и запрет встраивания.
- **91-6** — Сверить отображение с реальным ответом участника. Пока сервис и формат не подтверждены, оставить этот пункт blocked, SPEC-020 — draft.

## Отчёт

Вернуть JSON с полями `sha` и `checks`. Для каждого check_id указать
`status` (pass, fail, blocked, skipped), `mode` (static, mock, browser, live)
и `evidence` без секретов. Указать, какие поля реального ответа требуют
адаптации. Не считать демонстрационные карточки подтверждением интеграции.
