# #88 · Изображение задачи

[Issue](https://github.com/potionsnotusedlol/sub2pythonagent/issues/88) · [SPEC-018](../specs/SPEC-018_2026-12-10_db_todo-image-storage_v1.0_implemented.md) · `feature/88-task-image`

## Входные данные для агента

```json
{
  "issue": 88,
  "branch": "feature/88-task-image",
  "spec": "docs/specs/SPEC-018_2026-12-10_db_todo-image-storage_v1.0_implemented.md",
  "files": [
    "app/main.py",
    "app/models.py",
    "app/templates/edit.html",
    "requirements.txt"
  ],
  "related": [
    73,
    79,
    84,
    86,
    104
  ],
  "check_ids": [
    "88-1",
    "88-2",
    "88-3",
    "88-4"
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
$image = "test88:" + [guid]::NewGuid().ToString("N")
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
    assert b'multipart/form-data' in invoke('/edit/1')[1]
    assert db.execute('select image_path from todos').fetchone() == (None,)
    invoke('/image/1', status=404)
    print('SMOKE PASS #88')
finally:
    server.terminate()
    server.wait(timeout=10)
'@ | docker run --rm --network none -i --entrypoint python $image -
if ($LASTEXITCODE) { throw "Check failed" }
```

После всех проверок удалите только созданный тег командой `docker image rm --no-prune $image`.

## Сценарии приёмки

- **88-1** — В multipart POST /edit/{id} отправить PNG 1600×1300 RGB без сжатия, больше 5 МиБ. Сверить image_path, байты в /code/data/images и GET /image/{id}. Размер файла в байтах не ограничен.
- **88-2** — JPEG заменяет PNG, старый файл исчезает. Битый файл и разрешение 5000×4001 → 400. Ошибка заголовка или commit сохраняет старое изображение. При недоступном хранилище ожидать 503 без изменения записи.
- **88-3** — Отправить два одновременных POST с разными картинками на одну задачу. При конфликте ожидаются 303 и 409, при последовательном исполнении допустимы два 303. Должен остаться ровно один файл, соответствующий БД.
- **88-4** — Проверить /delete/{id} и /delete-page. Файлы удалены и GET даёт 404. Ошибка уборки после commit записывается в лог. В связке с #86 проверить пересоздание app. Совместное использование одного файла несколькими задачами требует отдельного решения.

## Формат отчёта

Верните JSON с одной записью на каждый check_id. Укажите status из pass, fail, blocked, skipped и mode из http, browser, cli, unittest, mock, static. Для fail приложите файл, строку и способ воспроизведения. В evidence укажите конкретные наблюдения, например HTTP-код и изменение числа строк. Не включайте токены. Пропуски не засчитывайте как успех. Для неподтверждённой внешней интеграции используйте blocked и отдельно опишите результат заглушки.

```json
{"issue":88,"branch":"feature/88-task-image","checks":[{"check_id":"88-1","status":"skipped","mode":"static","evidence":"Проверка ещё не выполнена"}]}
```
