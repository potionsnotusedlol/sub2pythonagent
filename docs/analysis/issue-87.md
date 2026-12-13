# #87 · Размер страницы и границы пагинации

[Issue](https://github.com/potionsnotusedlol/sub2pythonagent/issues/87) · [SPEC-010](../specs/SPEC-010_2026-12-10_ui_task-page-limit_v1.0_implemented.md) · `feature/87-page-limit`

## Входные данные для агента

```json
{
  "issue": 87,
  "branch": "feature/87-page-limit",
  "spec": "docs/specs/SPEC-010_2026-12-10_ui_task-page-limit_v1.0_implemented.md",
  "files": [
    "app/main.py",
    "app/templates/index.html"
  ],
  "related": [
    30,
    31,
    81,
    93,
    103,
    119
  ],
  "check_ids": [
    "87-1",
    "87-2",
    "87-3",
    "87-4"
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
```

Проверьте содержимое новых файлов. Для сборки возьмите временную копию рабочего состояния с новыми файлами, без .git, data, .env и секретов. Не меняйте исходное дерево, индекс, чужие контейнеры или GitHub.

## Быстрая проверка

Запускайте из корня копии в PowerShell 7. Приложение и тесты выполняются в Docker. Быстрая проверка охватывает часть критериев. Для остальных сценариев создайте отдельную чистую БД.

```powershell
$image = "test87:" + [guid]::NewGuid().ToString("N")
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
    for n in (0,-1,2**63):
        invoke('/?limit='+str(n),status=422)
        invoke('/delete-page',{'limit':n,'todo_ids':1},422)
    assert db.execute('select count(*) from todos').fetchone()[0] == 1
    invoke('/?limit=1&skip=1',status=404)
    print('SMOKE PASS #87')
finally:
    server.terminate()
    server.wait(timeout=10)
'@ | docker run --rm --network none -i --entrypoint python $image -
if ($LASTEXITCODE) { throw "Check failed" }
```

После всех проверок удалите только созданный тег командой `docker image rm --no-prune $image`.

## Сценарии приёмки

- **87-1** — Создать 5 задач. Ввести limit=2 и перейти на skip=1. Видны ID 3,2, значение формы равно 2. Проверить 1, 5, 6 и 9223372036854775807.
- **87-2** — limit=0, -1, 2.3, abc, 9223372036854775808 и skip=-1 → 422. При limit=2 и skip=3 → 404. Пустая база допускает страницу 0.
- **87-3** — POST /delete-page с существующим ID и limit=0 → 422, число строк прежнее. При удалении последней непустой страницы редирект должен вести на существующую страницу.
- **87-4** — При совмещении с #81 и #93 проверить путь /list и сохранение дат. Сохранение после добавления относится к #103. Номер SPEC-010 также использован в #119.

## Формат отчёта

Верните JSON с одной записью на каждый check_id. Укажите status из pass, fail, blocked, skipped и mode из http, browser, cli, unittest, mock, static. Для fail приложите файл, строку и способ воспроизведения. В evidence укажите конкретные наблюдения, например HTTP-код и изменение числа строк. Не включайте токены. Пропуски не засчитывайте как успех. Для неподтверждённой внешней интеграции используйте blocked и отдельно опишите результат заглушки.

```json
{"issue":87,"branch":"feature/87-page-limit","checks":[{"check_id":"87-1","status":"skipped","mode":"static","evidence":"Проверка ещё не выполнена"}]}
```
