# #83 · Генерация из командной строки

[Issue](https://github.com/potionsnotusedlol/sub2pythonagent/issues/83) · [SPEC-011](../specs/SPEC-011_2026-12-10_docker_generate-tags-count_v1.0_implemented.md) · `feature/83-generate-tags-count`

## Входные данные для агента

```json
{
  "issue": 83,
  "branch": "feature/83-generate-tags-count",
  "spec": "docs/specs/SPEC-011_2026-12-10_docker_generate-tags-count_v1.0_implemented.md",
  "files": [
    "scripts/generate.sh",
    "Dockerfile_generate",
    "app/main.py",
    "README.md"
  ],
  "related": [
    89,
    99,
    119
  ],
  "check_ids": [
    "83-1",
    "83-2",
    "83-3",
    "83-4"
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
$image = "test83:" + [guid]::NewGuid().ToString("N")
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
    invoke('/add', {'task':'asdas','tag':'учёба'},303)
    assert db.execute('select tag from todos where id=2').fetchone()[0] == 'учёба'
    print('SMOKE PASS #83')
finally:
    server.terminate()
    server.wait(timeout=10)
'@ | docker run --rm --network none -i --entrypoint python $image -
if ($LASTEXITCODE) { throw "Check failed" }
```

После всех проверок удалите только созданный тег командой `docker image rm --no-prune $image`.

## Сценарии приёмки

- **83-1** — В копии заменить FROM 2024-4-06-lr1 в Dockerfile_generate на тег только что собранного образа. Собрать docker build -f Dockerfile_generate -t $gen . с отдельным тегом $gen.
- **83-2** — Сервер и CLI запустить в одном изолированном сетевом пространстве. docker run --rm --network container:$id $gen без аргументов → +10 задач. В GROUP BY tag ожидаются учёба 4, личное 3, планы 3.
- **83-3** — Поднять второй Uvicorn на порту 8077 той же сети с той же тестовой БД. Аргументы 0004 8077 → +4. 0 → +0. Для -1, abc, 9223372036854775808 и 18446744073709551616 ожидается выход 2 до запросов.
- **83-4** — Подставить сервер, отвечающий 501, затем порт без сервера. Нужен ненулевой выход и отсутствие вставок. При интеграции с #119 сохранить tag и author_id в /add.

## Формат отчёта

Верните JSON с одной записью на каждый check_id. Укажите status из pass, fail, blocked, skipped и mode из http, browser, cli, unittest, mock, static. Для fail приложите файл, строку и способ воспроизведения. В evidence укажите конкретные наблюдения, например HTTP-код и изменение числа строк. Не включайте токены. Пропуски не засчитывайте как успех. Для неподтверждённой внешней интеграции используйте blocked и отдельно опишите результат заглушки.

```json
{"issue":83,"branch":"feature/83-generate-tags-count","checks":[{"check_id":"83-1","status":"skipped","mode":"static","evidence":"Проверка ещё не выполнена"}]}
```
