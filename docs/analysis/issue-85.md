# #85 · Тесты импорта и редактирования

[Issue](https://github.com/potionsnotusedlol/sub2pythonagent/issues/85) · [SPEC-016](../specs/SPEC-016_2026-12-10_api_import-and-edit-tests_v1.0_implemented.md) · `test/85-import-edit`

## Входные данные для агента

```json
{
  "issue": 85,
  "branch": "test/85-import-edit",
  "spec": "docs/specs/SPEC-016_2026-12-10_api_import-and-edit-tests_v1.0_implemented.md",
  "files": [
    "app/tests/test_tasks.py",
    "requirements.txt",
    "README.md"
  ],
  "related": [
    86,
    90
  ],
  "check_ids": [
    "85-1",
    "85-2",
    "85-3",
    "85-4"
  ],
  "database": "sqlite",
  "browser": false
}
```

Сверьте ветку и ссылку Issue в SPEC, затем прочитайте CLAUDE.md, README.md, docs/specs/README.md и указанные файлы. Номер SPEC в соседней ветке может относиться к другой задаче.

```powershell
git --no-optional-locks status --short --branch
git diff HEAD
git diff --cached
git ls-files --others --exclude-standard
```

Проверьте содержимое новых файлов. Для сборки возьмите временную копию рабочего состояния с новыми файлами, без .git, data, .env и секретов. Не меняйте исходное дерево, индекс, чужие контейнеры или GitHub.

## Быстрая проверка

Запускайте из корня копии в PowerShell 7. Приложение и тесты выполняются в Docker. Быстрая проверка охватывает часть критериев. Для остальных сценариев создайте отдельную чистую БД.

```powershell
$image = "test85:" + [guid]::NewGuid().ToString("N")
docker build -t $image .
if ($LASTEXITCODE) { throw "Build failed" }
docker run --rm --network none --entrypoint python $image -m unittest discover -s tests -k TaskTests -v
if ($LASTEXITCODE) { throw "Check failed" }
```

Для полного прогона выполните `docker run --rm --network none --entrypoint python $image -m unittest discover -s tests -v` на этом же образе. После всех проверок удалите только созданный тег командой `docker image rm --no-prune $image`.

## Сценарии приёмки

- **85-1** — В автономном режиме отобрать TaskTests. Обе проверки должны пройти на SQLite в памяти, включая очистку описания, дату выполнения и отказ для 501 символа.
- **85-2** — Ветка основана на #90. Для полного прогона использовать её собственную сборку с импортом. Ожидается 6 тестов, 0 skipped. Внешний GitLab заменяет MockTransport.
- **85-3** — Без GET или POST /import_issues полный набор должен завершиться ошибкой, даже если редактирование исправно. При отсутствии #90 отметить полную проверку как blocked, автономную оценить отдельно.
- **85-4** — С database.py из #86 и объединёнными зависимостями повторить полный набор без переменных PostgreSQL. Проверить все 6 тестов. Реальный PostgreSQL проверяется отдельно в #86.

## Формат отчёта

Верните JSON с одной записью на каждый check_id. Укажите status из pass, fail, blocked, skipped и mode из http, browser, cli, unittest, mock, static. Для fail приложите файл, строку и способ воспроизведения. В evidence укажите конкретные наблюдения, например HTTP-код и изменение числа строк. Не включайте токены. Пропуски не засчитывайте как успех. Для неподтверждённой внешней интеграции используйте blocked и отдельно опишите результат заглушки.

```json
{"issue":85,"branch":"test/85-import-edit","checks":[{"check_id":"85-1","status":"skipped","mode":"static","evidence":"Проверка ещё не выполнена"}]}
```
