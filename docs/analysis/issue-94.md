# #94 · Подтверждения действий

[Issue](https://github.com/potionsnotusedlol/sub2pythonagent/issues/94) · [SPEC-015](../specs/SPEC-015_2026-12-10_ui_action-confirmations_v1.0_draft.md) · `feature/94-confirmations`

## Входные данные для агента

```json
{
  "issue": 94,
  "branch": "feature/94-confirmations",
  "spec": "docs/specs/SPEC-015_2026-12-10_ui_action-confirmations_v1.0_draft.md",
  "files": [
    "app/templates/base.html",
    "app/templates/index.html"
  ],
  "related": [
    68,
    69,
    90
  ],
  "check_ids": [
    "94-1",
    "94-2",
    "94-3",
    "94-4"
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
$image = "test94:" + [guid]::NewGuid().ToString("N")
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
    page = invoke('/')[1]
    assert b'window.confirm' in page and b'preventDefault' in page
    assert all(route in page for route in (b'/import_issues', b'\x22/export\x22', b'/import.xlsx'))
    print('SMOKE PASS #94')
finally:
    server.terminate()
    server.wait(timeout=10)
'@ | docker run --rm --network none -i --entrypoint python $image -
if ($LASTEXITCODE) { throw "Check failed" }
```

После всех проверок удалите только созданный тег командой `docker image rm --no-prune $image`.

## Сценарии приёмки

- **94-1** — В Chromium перехватывать dialog и события request. Для одиночного и массового удаления проверять один диалог, при отмене 0 POST и неизменную БД, при согласии 1 POST.
- **94-2** — В копии #90 с base.html из #94 заполнить настоящую форму /import_issues фиктивными данными. Проверить отмену и подтверждение без обращения к реальному серверу.
- **94-3** — Взять реальную форму из #147. Для POST /export отмена даёт ноль запросов, подтверждение один запрос. Повторить для старого адреса POST /excel и отдельной формы POST /import.xlsx.
- **94-4** — GET /export открывает страницу без вопроса. GET /export.xlsx скачивает файл без вопроса. Использовать отдельную временную базу.

## Формат отчёта

Верните JSON с одной записью на каждый check_id. Укажите status из pass, fail, blocked, skipped и mode из http, browser, cli, unittest, mock, static. Для fail приложите файл, строку и способ воспроизведения. В evidence укажите конкретные наблюдения, например HTTP-код и изменение числа строк. Не включайте токены. Пропуски не засчитывайте как успех. Для неподтверждённой внешней интеграции используйте blocked и отдельно опишите результат заглушки.

```json
{"issue":94,"branch":"feature/94-confirmations","checks":[{"check_id":"94-1","status":"skipped","mode":"static","evidence":"Проверка ещё не выполнена"}]}
```
