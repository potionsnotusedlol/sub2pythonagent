# #92 · Текущий интерфейс Telegram Mini App

[Issue](https://github.com/potionsnotusedlol/sub2pythonagent/issues/92) · [SPEC-021](../specs/SPEC-021_2026-12-10_ui_telegram-mini-app_v1.0_draft.md) · `chore/92-telegram-mini-app`

## Входные данные для агента

```json
{
  "issue": 92,
  "branch": "chore/92-telegram-mini-app",
  "spec": "docs/specs/SPEC-021_2026-12-10_ui_telegram-mini-app_v1.0_draft.md",
  "files": [
    "app/templates/base.html",
    "README.md"
  ],
  "related": [
    78,
    95,
    107
  ],
  "check_ids": [
    "92-1",
    "92-2",
    "92-3",
    "92-4"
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
$image = "test92:" + [guid]::NewGuid().ToString("N")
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
    assert invoke('/')[1].count(b'telegram-web-app.js') == 1
    assert b'miniApp.ready()' in invoke('/edit/1')[1]
    print('SMOKE PASS #92')
finally:
    server.terminate()
    server.wait(timeout=10)
'@ | docker run --rm --network none -i --entrypoint python $image -
if ($LASTEXITCODE) { throw "Check failed" }
```

После всех проверок удалите только созданный тег командой `docker image rm --no-prune $image`.

## Сценарии приёмки

- **92-1** — Проверить адаптивный viewport, единственный скрипт telegram-web-app.js и работу обычного списка при недоступном SDK.
- **92-2** — Подменить объект Telegram.WebApp до загрузки. С непустым initData проверить вызов ready(), пагинацию и переход к редактированию. Без initData приложение остаётся доступным.
- **92-3** — При доступном SDK подтвердить его загрузку и наличие WebApp отдельно. Для настоящей приёмки открыть проект через согласованный HTTPS-адрес и бота в Telegram.
- **92-4** — В совместной копии с #95 оставить один SDK и проверить профиль после перехода. Не публиковать сервис и не перенастраивать бота в ходе анализа.

## Формат отчёта

Верните JSON с одной записью на каждый check_id. Укажите status из pass, fail, blocked, skipped и mode из http, browser, cli, unittest, mock, static. Для fail приложите файл, строку и способ воспроизведения. В evidence укажите конкретные наблюдения, например HTTP-код и изменение числа строк. Не включайте токены. Пропуски не засчитывайте как успех. Для неподтверждённой внешней интеграции используйте blocked и отдельно опишите результат заглушки.

```json
{"issue":92,"branch":"chore/92-telegram-mini-app","checks":[{"check_id":"92-1","status":"skipped","mode":"static","evidence":"Проверка ещё не выполнена"}]}
```
