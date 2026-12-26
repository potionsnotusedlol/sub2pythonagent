# #82 · Выгрузка XLSX

[Issue](https://github.com/potionsnotusedlol/sub2pythonagent/issues/82) · [SPEC-008](../specs/SPEC-008_2026-12-10_api_todo-xlsx-export_v1.0_implemented.md) · `feature/82-xlsx-export`

## Входные данные для агента

```json
{
  "issue": 82,
  "branch": "feature/82-xlsx-export",
  "spec": "docs/specs/SPEC-008_2026-12-10_api_todo-xlsx-export_v1.0_implemented.md",
  "files": [
    "app/main.py",
    "app/templates/index.html",
    "requirements.txt"
  ],
  "related": [
    68,
    69,
    112
  ],
  "check_ids": [
    "82-1",
    "82-2",
    "82-3",
    "82-4"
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
$image = "test82:" + [guid]::NewGuid().ToString("N")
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
    from openpyxl import load_workbook
    from io import BytesIO
    invoke('/edit/1', {'task':'=1+2','details':'я'*32767},303)
    book = load_workbook(BytesIO(invoke('/export.xlsx')[1]))
    assert book.active['B2'].data_type == 's' and len(book.active['C2'].value) == 32767
    for value in ['я'*32768,'a\x0bb']:
        invoke('/edit/1', {'task':'test','details':value},303)
        assert b'details' in invoke('/export.xlsx',status=422)[1]
    print('SMOKE PASS #82')
finally:
    server.terminate()
    server.wait(timeout=10)
'@ | docker run --rm --network none -i --entrypoint python $image -
if ($LASTEXITCODE) { throw "Check failed" }
```

После всех проверок удалите только созданный тег командой `docker image rm --no-prune $image`.

## Сценарии приёмки

- **82-1** — Добавить 15 задач, запросить /export.xlsx. Проверить attachment todos.xlsx и MIME spreadsheetml. Открыть через openpyxl.load_workbook с data_only=False.
- **82-2** — Сверить строки всех страниц по id с SELECT id,title,details,completed,tag,created_at,completed_at FROM todos ORDER BY id. Даты сравнивать до миллисекунд, NULL как пустую ячейку, completed как bool.
- **82-3** — Проверить кириллицу, =1+2 и =кириллица в строковых полях. Ячеек типа f быть не должно. Описание из 32767 букв сохраняется полностью.
- **82-4** — 32768 букв или U+000B в details → 422 с ID и именем поля. Не допускается выдача обрезанной книги. /export у #68 и файл /export.xlsx имеют разное назначение. Коллизия SPEC-008 с #112.

## Формат отчёта

Верните JSON с одной записью на каждый check_id. Укажите status из pass, fail, blocked, skipped и mode из http, browser, cli, unittest, mock, static. Для fail приложите файл, строку и способ воспроизведения. В evidence укажите конкретные наблюдения, например HTTP-код и изменение числа строк. Не включайте токены. Пропуски не засчитывайте как успех. Для неподтверждённой внешней интеграции используйте blocked и отдельно опишите результат заглушки.

```json
{"issue":82,"branch":"feature/82-xlsx-export","checks":[{"check_id":"82-1","status":"skipped","mode":"static","evidence":"Проверка ещё не выполнена"}]}
```
