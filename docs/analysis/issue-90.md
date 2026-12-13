# #90 · Импорт задач GitLab и GitWork

[Issue](https://github.com/potionsnotusedlol/sub2pythonagent/issues/90) · [SPEC-019](../specs/SPEC-019_2026-12-10_ui_gitlab-issue-import_v1.0_implemented.md) · `feature/90-import-issues`

## Входные данные для агента

```json
{
  "issue": 90,
  "branch": "feature/90-import-issues",
  "spec": "docs/specs/SPEC-019_2026-12-10_ui_gitlab-issue-import_v1.0_implemented.md",
  "files": [
    "app/main.py",
    "app/issue_import.py",
    "app/templates/index.html",
    "app/templates/import_issues.html",
    "requirements.txt",
    "README.md"
  ],
  "related": [
    80,
    85,
    94
  ],
  "check_ids": [
    "90-1",
    "90-2",
    "90-3",
    "90-4"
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
$image = "test90:" + [guid]::NewGuid().ToString("N")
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
    assert b'type="password"' in invoke('/import_issues')[1]
    response = invoke('/import_issues',{'url':'http://invalid.example/a/b','token':'dummy-only'},400)
    assert b'dummy-only' not in response[1]
    assert db.execute('select count(*) from todos').fetchone()[0] == 1
    print('SMOKE PASS #90')
finally:
    server.terminate()
    server.wait(timeout=10)
'@ | docker run --rm --network none -i --entrypoint python $image -
if ($LASTEXITCODE) { throw "Check failed" }
```

После всех проверок удалите только созданный тег командой `docker image rm --no-prune $image`.

## Сценарии приёмки

- **90-1** — GET /import_issues → форма URL и password. Для тестов подменить исходящий httpx через MockTransport. Разрешить тестовый GitWork в TODO_GITLAB_HOSTS. Проверить HTTPS, разрешённый хост, вложенный путь с .git, заголовок PRIVATE-TOKEN с фиктивным значением.
- **90-2** — Ожидать page=1, per_page=100, state=all. Проверить X-Next-Page и 100+1 записей без заголовка. 499,500,501 символ описания → 499,500,500. Пустое и null → пустая строка. 01:00+03 → 22:00 UTC предыдущего дня.
- **90-3** — При 401, отказе 403 второй страницы, тайм-ауте, description=false, повторе номера страницы или плохом URL ожидать 400 без частичной записи и токена в ответе.
- **90-4** — В связке с #85 выполнить полный набор unittest. Отдельно отметить доступность фактического GitWork API v4. Повторный запуск создаёт новые задачи.

## Формат отчёта

Верните JSON с одной записью на каждый check_id. Укажите status из pass, fail, blocked, skipped и mode из http, browser, cli, unittest, mock, static. Для fail приложите файл, строку и способ воспроизведения. В evidence укажите конкретные наблюдения, например HTTP-код и изменение числа строк. Не включайте токены. Пропуски не засчитывайте как успех. Для неподтверждённой внешней интеграции используйте blocked и отдельно опишите результат заглушки.

```json
{"issue":90,"branch":"feature/90-import-issues","checks":[{"check_id":"90-1","status":"skipped","mode":"static","evidence":"Проверка ещё не выполнена"}]}
```
