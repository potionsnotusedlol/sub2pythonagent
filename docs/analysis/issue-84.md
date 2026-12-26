# #84 · Даты при редактировании

[Issue](https://github.com/potionsnotusedlol/sub2pythonagent/issues/84) · [SPEC-009](../specs/SPEC-009_2026-12-10_ui_edit-task-timestamps_v1.0_implemented.md) · `feature/84-edit-task-timestamps`

## Входные данные для агента

```json
{
  "issue": 84,
  "branch": "feature/84-edit-task-timestamps",
  "spec": "docs/specs/SPEC-009_2026-12-10_ui_edit-task-timestamps_v1.0_implemented.md",
  "files": [
    "app/main.py",
    "app/templates/edit.html",
    "app/templates/index.html",
    "app/templates/task_times.html",
    "app/templates/base.html"
  ],
  "related": [
    88,
    120
  ],
  "check_ids": [
    "84-1",
    "84-2",
    "84-3",
    "84-4"
  ],
  "database": "sqlite",
  "browser": true
}
```

Сверьте ветку и ссылку Issue в SPEC, затем прочитайте CLAUDE.md, README.md, docs/specs/README.md и указанные файлы. Номер SPEC в соседней ветке может относиться к другой задаче.

```powershell
git --no-optional-locks status --short --branch
git diff HEAD
git diff --cached
git ls-files --others --exclude-standard
git diff master...HEAD
```

Проверьте содержимое новых файлов. Для сборки возьмите временную копию рабочего состояния с новыми файлами, без .git, data, .env и секретов. Не меняйте исходное дерево, индекс, чужие контейнеры или GitHub.

## Быстрая проверка

Запускайте из корня копии в PowerShell 7. Приложение и тесты выполняются в Docker. Быстрая проверка охватывает часть критериев. Для остальных сценариев создайте отдельную чистую БД.

```powershell
$image = "test84:" + [guid]::NewGuid().ToString("N")
docker build -t $image .
if ($LASTEXITCODE) { throw "Build failed" }
@'
import sqlite3, subprocess, time
from urllib.parse import urlencode
from http.client import HTTPConnection

def invoke(path, fields=None, status=200):
    c = HTTPConnection('127.0.0.1', 8000, timeout=15)
    c.request('GET' if fields is None else 'POST', path,
              None if fields is None else urlencode(fields),
              {'Content-Type':'application/x-www-form-urlencoded'})
    r = c.getresponse()
    body = r.read()
    c.close()
    assert r.status == status, (path, status, r.status)
    return r, body

server = subprocess.Popen(['uvicorn','main:app'], stdout=subprocess.DEVNULL)
try:
    for _ in range(100):
        if server.poll() is not None:
            raise RuntimeError('startup failed')
        try:
            invoke('/')
            break
        except ConnectionRefusedError:
            time.sleep(0.1)
    else:
        raise TimeoutError('startup timeout')
    invoke('/add', {'task':'probe-task'},303)
    db = sqlite3.connect('../data/db.sqlite')
    assert invoke('/edit/1')[1].count(b'<time ') == 1
    invoke('/toggle/1',{},303)
    assert invoke('/edit/1',{'task':'x'*501},400)[1].count(b'<time ') == 2
    print('SMOKE PASS #84')
finally:
    server.terminate()
    server.wait(timeout=10)
'@ | docker run --rm --network none -i --entrypoint python $image -
if ($LASTEXITCODE) { throw "Check failed" }
```

После всех проверок удалите только созданный тег командой `docker image rm --no-prune $image`.

## Сценарии приёмки

- **84-1** — Прочитать git diff master...HEAD и git show для d5b4337, a34a500. В локальном diff может быть только согласованный статус implemented. Коллизия SPEC-009 с PNG из #120.
- **84-2** — До запуска создать старую таблицу todos(id INTEGER PRIMARY KEY, task TEXT, completed BOOLEAN) и строку без дат. На /edit/1 текст сохранён, дата создания обозначена прочерком, завершение скрыто.
- **84-3** — Создать и выполнить задачу, проверить две метки time. POST /edit/{id} с 501 символом → 400, обе метки сохраняются. После повторного открытия завершение скрыто.
- **84-4** — В Chromium Europe/Moscow проверить 2026-12-10T23:59:00Z → 11.12.2026 02:59. При совмещении с #88 сохранить даты и image_path в контексте ошибки.

## Формат отчёта

Верните JSON с одной записью на каждый check_id. Укажите status из pass, fail, blocked, skipped и mode из http, browser, cli, unittest, mock, static. Для fail приложите файл, строку и способ воспроизведения. В evidence укажите конкретные наблюдения, например HTTP-код и изменение числа строк. Не включайте токены. Пропуски не засчитывайте как успех. Для неподтверждённой внешней интеграции используйте blocked и отдельно опишите результат заглушки.

```json
{"issue":84,"branch":"feature/84-edit-task-timestamps","checks":[{"check_id":"84-1","status":"skipped","mode":"static","evidence":"Проверка ещё не выполнена"}]}
```
