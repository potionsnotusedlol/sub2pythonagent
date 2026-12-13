# #89 · Ползунок генерации

[Issue](https://github.com/potionsnotusedlol/sub2pythonagent/issues/89) · [SPEC-014](../specs/SPEC-014_2026-12-10_ui_task-generator-page_v1.0_implemented.md) · `feature/89-generator`

## Входные данные для агента

```json
{
  "issue": 89,
  "branch": "feature/89-generator",
  "spec": "docs/specs/SPEC-014_2026-12-10_ui_task-generator-page_v1.0_implemented.md",
  "files": [
    "app/main.py",
    "app/templates/generator.html",
    "app/templates/index.html"
  ],
  "related": [
    83,
    99
  ],
  "check_ids": [
    "89-1",
    "89-2",
    "89-3",
    "89-4"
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
$image = "test89:" + [guid]::NewGuid().ToString("N")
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
    assert b'type="range"' in invoke('/generator')[1]
    for n in (1,1000,0,1001):
        invoke('/generate',{'count':n},303 if 1 <= n <= 1000 else 422)
    invoke('/generate',{},303)
    assert db.execute('select count(*) from todos').fetchone()[0] == 1012
    print('SMOKE PASS #89')
finally:
    server.terminate()
    server.wait(timeout=10)
'@ | docker run --rm --network none -i --entrypoint python $image -
if ($LASTEXITCODE) { throw "Check failed" }
```

После всех проверок удалите только созданный тег командой `docker image rm --no-prune $image`.

## Сценарии приёмки

- **89-1** — Перейти из списка на /generator. Проверить input range с min=1, max=1000, step=1 и начальным значением 10.
- **89-2** — В браузере нажать Home, ArrowRight, End. Видимый output показывает соответственно 1, 2 и 1000.
- **89-3** — Снять COUNT(*) до и после POST /generate. При count=1 и 1000 ожидаются 303 и прирост на указанное число. При 0 и 1001 → 422 и прирост 0.
- **89-4** — Старая кнопка отправляет POST без count и создаёт 10 записей. Сверить с #99, не регистрировать второй POST /generate.

## Формат отчёта

Верните JSON с одной записью на каждый check_id. Укажите status из pass, fail, blocked, skipped и mode из http, browser, cli, unittest, mock, static. Для fail приложите файл, строку и способ воспроизведения. В evidence укажите конкретные наблюдения, например HTTP-код и изменение числа строк. Не включайте токены. Пропуски не засчитывайте как успех. Для неподтверждённой внешней интеграции используйте blocked и отдельно опишите результат заглушки.

```json
{"issue":89,"branch":"feature/89-generator","checks":[{"check_id":"89-1","status":"skipped","mode":"static","evidence":"Проверка ещё не выполнена"}]}
```
