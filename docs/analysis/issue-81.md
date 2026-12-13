# #81 · Список и страница визуализации

[Issue](https://github.com/potionsnotusedlol/sub2pythonagent/issues/81) · [SPEC-012](../specs/SPEC-012_2026-12-10_ui_list-and-visualize-pages_v1.0_implemented.md) · `refactor/81-list-visualize`

## Входные данные для агента

```json
{
  "issue": 81,
  "branch": "refactor/81-list-visualize",
  "spec": "docs/specs/SPEC-012_2026-12-10_ui_list-and-visualize-pages_v1.0_implemented.md",
  "files": [
    "app/main.py",
    "app/templates/index.html",
    "app/templates/visualize.html",
    "app/static/visualization.png",
    "README.md"
  ],
  "related": [
    98,
    112,
    120
  ],
  "check_ids": [
    "81-1",
    "81-2",
    "81-3",
    "81-4"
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
$image = "test81:" + [guid]::NewGuid().ToString("N")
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
            invoke('/list')
            break
        except ConnectionRefusedError:
            time.sleep(0.1)
    else:
        raise TimeoutError('startup timeout')
    invoke('/add', {'task':'probe-task'},303)
    db = sqlite3.connect('../data/db.sqlite')
    assert invoke('/?limit=2', status=307)[0].getheader('Location') == '/list?limit=2'
    assert b'/visualize' in invoke('/list')[1]
    assert b'<img' in invoke('/visualize')[1]
    assert invoke('/static/visualization.png')[1].startswith(b'\x89PNG')
    print('SMOKE PASS #81')
finally:
    server.terminate()
    server.wait(timeout=10)
'@ | docker run --rm --network none -i --entrypoint python $image -
if ($LASTEXITCODE) { throw "Check failed" }
```

После всех проверок удалите только созданный тег командой `docker image rm --no-prune $image`.

## Сценарии приёмки

- **81-1** — GET /?limit=2&skip=1 → 307 на /list с теми же параметрами. Из семи записей на второй странице видны ID 5 и 4. После CRUD и генерации проверить Location и ссылки пагинации.
- **81-2** — Список и /visualize связаны в обе стороны. Без провайдера HTML содержит подпись примера, /static/visualization.png начинается с сигнатуры PNG и не меняется вместе с задачами.
- **81-3** — В копии #120 изменить адрес декоратора PNG с /visualize на /visualize.png. Сохранить обработчики и зависимости обоих сервисов. На общей БД после добавления задачи меняется PNG, HTML сохраняется. kind=bad у PNG → 400.
- **81-4** — Для внешнего сервиса задать TODO_VISUALIZATION_URL. В Chromium проверить naturalWidth > 0. У #112 ссылка / должна пройти редирект. Два GET /visualize в одном приложении блокируют интеграцию.

## Формат отчёта

Верните JSON с одной записью на каждый check_id. Укажите status из pass, fail, blocked, skipped и mode из http, browser, cli, unittest, mock, static. Для fail приложите файл, строку и способ воспроизведения. В evidence укажите конкретные наблюдения, например HTTP-код и изменение числа строк. Не включайте токены. Пропуски не засчитывайте как успех. Для неподтверждённой внешней интеграции используйте blocked и отдельно опишите результат заглушки.

```json
{"issue":81,"branch":"refactor/81-list-visualize","checks":[{"check_id":"81-1","status":"skipped","mode":"static","evidence":"Проверка ещё не выполнена"}]}
```
