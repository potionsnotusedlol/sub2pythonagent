# #91 · Открытие Java-приложения

[Issue](https://github.com/potionsnotusedlol/sub2pythonagent/issues/91) · [SPEC-020](../specs/SPEC-020_2026-12-10_ui_java-app-page_v1.0_draft.md) · `feature/91-java-app`

## Входные данные для агента

```json
{
  "issue": 91,
  "branch": "feature/91-java-app",
  "spec": "docs/specs/SPEC-020_2026-12-10_ui_java-app-page_v1.0_draft.md",
  "files": [
    "app/main.py",
    "app/templates/java_app.html",
    "app/templates/index.html",
    "README.md"
  ],
  "related": [
    77,
    106,
    110
  ],
  "check_ids": [
    "91-1",
    "91-2",
    "91-3",
    "91-4"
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
$image = "test91:" + [guid]::NewGuid().ToString("N")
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
    assert b'<iframe' not in invoke('/java-app')[1]
    print('SMOKE PASS #91')
finally:
    server.terminate()
    server.wait(timeout=10)
'@ | docker run --rm --network none -i --entrypoint python $image -
if ($LASTEXITCODE) { throw "Check failed" }
```

После всех проверок удалите только созданный тег командой `docker image rm --no-prune $image`.

## Сценарии приёмки

- **91-1** — Без TODO_JAVA_APP_URL на /java-app ожидается 200 и сообщение о незаданном адресе, iframe отсутствует.
- **91-2** — Поочерёдно проверить http://[bad, https://example.org:abc, http://example.org:90000 и file:///tmp/a. Не должно быть 500 и iframe.
- **91-3** — Настроить URL тестового HTTP-сервиса и проверить видимое содержимое iframe и открытие новой вкладки. Адрес должен быть доступен браузеру.
- **91-4** — Окончательная приёмка требует адреса Java участника. Проверить запрет встраивания и запасную ссылку. Тестовый HTTP-сервис отмечать как mock.

## Формат отчёта

Верните JSON с одной записью на каждый check_id. Укажите status из pass, fail, blocked, skipped и mode из http, browser, cli, unittest, mock, static. Для fail приложите файл, строку и способ воспроизведения. В evidence укажите конкретные наблюдения, например HTTP-код и изменение числа строк. Не включайте токены. Пропуски не засчитывайте как успех. Для неподтверждённой внешней интеграции используйте blocked и отдельно опишите результат заглушки.

```json
{"issue":91,"branch":"feature/91-java-app","checks":[{"check_id":"91-1","status":"skipped","mode":"static","evidence":"Проверка ещё не выполнена"}]}
```
