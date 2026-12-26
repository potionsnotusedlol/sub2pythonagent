# #95 · Профиль пользователя Telegram

[Issue](https://github.com/potionsnotusedlol/sub2pythonagent/issues/95) · [SPEC-022](../specs/SPEC-022_2026-12-10_ui_telegram-user-data_v1.0_draft.md) · `feature/95-telegram-user`

## Входные данные для агента

```json
{
  "issue": 95,
  "branch": "feature/95-telegram-user",
  "spec": "docs/specs/SPEC-022_2026-12-10_ui_telegram-user-data_v1.0_draft.md",
  "files": [
    "app/templates/base.html"
  ],
  "related": [
    92,
    107
  ],
  "check_ids": [
    "95-1",
    "95-2",
    "95-3",
    "95-4"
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
$image = "test95:" + [guid]::NewGuid().ToString("N")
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
    assert b'id="telegram-user" hidden' in page and b'profile.textContent' in page
    print('SMOKE PASS #95')
finally:
    server.terminate()
    server.wait(timeout=10)
'@ | docker run --rm --network none -i --entrypoint python $image -
if ($LASTEXITCODE) { throw "Check failed" }
```

После всех проверок удалите только созданный тег командой `docker image rm --no-prune $image`.

## Сценарии приёмки

- **95-1** — В обычном браузере и при пустом initData элемент #telegram-user скрыт, ошибок JavaScript нет.
- **95-2** — До загрузки подставить WebApp с тестовыми first_name, last_name и username. Ожидается Имя Фамилия (@user). Без username остаётся имя, без фамилии нет undefined.
- **95-3** — Проверить строку с угловыми скобками как текст и отсутствие HTML-вставки. Профиль предназначен для вывода, он не подтверждает личность.
- **95-4** — В объединённой копии с #92 один SDK, вызов ready() и профиль после переходов. Для приёмки сверить данные с текущим пользователем в Telegram без сохранения initData.

## Формат отчёта

Верните JSON с одной записью на каждый check_id. Укажите status из pass, fail, blocked, skipped и mode из http, browser, cli, unittest, mock, static. Для fail приложите файл, строку и способ воспроизведения. В evidence укажите конкретные наблюдения, например HTTP-код и изменение числа строк. Не включайте токены. Пропуски не засчитывайте как успех. Для неподтверждённой внешней интеграции используйте blocked и отдельно опишите результат заглушки.

```json
{"issue":95,"branch":"feature/95-telegram-user","checks":[{"check_id":"95-1","status":"skipped","mode":"static","evidence":"Проверка ещё не выполнена"}]}
```
