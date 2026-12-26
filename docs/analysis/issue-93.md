# #93 · Календарь создания задач

[Issue](https://github.com/potionsnotusedlol/sub2pythonagent/issues/93) · [SPEC-013](../specs/SPEC-013_2026-12-10_ui_created-date-filter_v1.0_implemented.md) · `feature/93-created-filter`

## Входные данные для агента

```json
{
  "issue": 93,
  "branch": "feature/93-created-filter",
  "spec": "docs/specs/SPEC-013_2026-12-10_ui_created-date-filter_v1.0_implemented.md",
  "files": [
    "app/main.py",
    "app/templates/index.html"
  ],
  "related": [
    81,
    87,
    103,
    119
  ],
  "check_ids": [
    "93-1",
    "93-2",
    "93-3",
    "93-4"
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
$image = "test93:" + [guid]::NewGuid().ToString("N")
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
    db.execute("update todos set created_at='2026-12-10 23:59:59.999999'")
    db.commit()
    assert b'probe-task' in invoke('/?from=2026-12-10&to=2026-12-10')[1]
    assert b'probe-task' not in invoke('/?to=2026-12-11')[1]
    invoke('/?from=2026-12-11&to=2026-12-10',status=422)
    print('SMOKE PASS #93')
finally:
    server.terminate()
    server.wait(timeout=10)
'@ | docker run --rm --network none -i --entrypoint python $image -
if ($LASTEXITCODE) { throw "Check failed" }
```

После всех проверок удалите только созданный тег командой `docker image rm --no-prune $image`.

## Сценарии приёмки

- **93-1** — Создать фикстуры created_at за мгновение до 10 декабря, 10 декабря в 00:00:00 и 23:59:59.999999, в полночь 11 декабря и NULL. Использовать 2026 год и UTC.
- **93-2** — GET /?from=2026-12-10&to=2026-12-10 включает две граничные записи. Только from или только to включает также 11 декабря. Дата выполнения не влияет.
- **93-3** — Проверить нативные date в браузере, limit=1, переход на вторую страницу с обеими датами. Невалидная дата и обратный диапазон → 422.
- **93-4** — В Europe/Moscow карточка позднего вечера UTC показывает уже следующий день. Границы календаря подписаны UTC. Учитывать смену / на /list в #81.

## Формат отчёта

Верните JSON с одной записью на каждый check_id. Укажите status из pass, fail, blocked, skipped и mode из http, browser, cli, unittest, mock, static. Для fail приложите файл, строку и способ воспроизведения. В evidence укажите конкретные наблюдения, например HTTP-код и изменение числа строк. Не включайте токены. Пропуски не засчитывайте как успех. Для неподтверждённой внешней интеграции используйте blocked и отдельно опишите результат заглушки.

```json
{"issue":93,"branch":"feature/93-created-filter","checks":[{"check_id":"93-1","status":"skipped","mode":"static","evidence":"Проверка ещё не выполнена"}]}
```
