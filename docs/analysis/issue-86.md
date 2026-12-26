# #86 · PostgreSQL и постоянные тома

[Issue](https://github.com/potionsnotusedlol/sub2pythonagent/issues/86) · [SPEC-017](../specs/SPEC-017_2026-12-10_db_postgresql-migration_v1.0_implemented.md) · `chore/86-postgresql`

## Входные данные для агента

```json
{
  "issue": 86,
  "branch": "chore/86-postgresql",
  "spec": "docs/specs/SPEC-017_2026-12-10_db_postgresql-migration_v1.0_implemented.md",
  "files": [
    "app/database.py",
    "app/models.py",
    "compose.yaml",
    "requirements.txt",
    "README.md"
  ],
  "related": [
    72,
    85,
    88,
    119
  ],
  "check_ids": [
    "86-1",
    "86-2",
    "86-3",
    "86-4"
  ],
  "database": "postgresql",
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

В новой копии замените публикацию 8000:8000 на 127.0.0.1::8000. Используйте один PowerShell-процесс и уникальное имя проекта.

```powershell
$project = "test86-" + [guid]::NewGuid().ToString("N")
$env:POSTGRES_PASSWORD = [guid]::NewGuid().ToString("N")
docker compose -p $project up --build -d --wait
if ($LASTEXITCODE) { throw "Compose startup failed" }
$ready = $false
foreach ($attempt in 1..30) {
    docker compose -p $project exec -T app python -c "import urllib.request as u; assert u.urlopen('http://127.0.0.1:8000/',timeout=2).status == 200" 2>$null
    if (!$LASTEXITCODE) { $ready = $true; break }
    Start-Sleep 1
}
if (!$ready) { throw "HTTP startup failed" }
docker compose -p $project exec -T db psql -U todo -c 'select * from todos'
docker compose -p $project port app 8000
```

После всех перезапусков удалите только свой временный проект и его тома командой `docker compose -p $project down -v`. Сбросьте тестовую переменную окружения.

## Сценарии приёмки

- **86-1** — На пустом томе проверить CRUD, пагинацию, SELECT * FROM todos через psql. После down без -v и повторного up с тем же проектом строки должны сохраниться.
- **86-2** — В новом отдельном проекте запустить сначала db. Создать todos(id serial primary key, task text, completed boolean, tag text), вставить задачу. Запустить app дважды. title сохраняет текст, id, completed и tag прежние, details и обе даты доступны.
- **86-3** — Добавить модель #88 в копии, собрать объединённый образ. GET / → 200 на заполненной базе, старые image_path пусты. Аналогично проверить author_id из #119 при доступности модели.
- **86-4** — Загрузить PNG в редакторе и пересоздать только app с --force-recreate --no-deps. Сверить путь в БД, байты и HTTP 200 по /image/{id}. Нужны тома todos и images. Импорт старой SQLite-базы не предусмотрен.

## Формат отчёта

Верните JSON с одной записью на каждый check_id. Укажите status из pass, fail, blocked, skipped и mode из http, browser, cli, unittest, mock, static. Для fail приложите файл, строку и способ воспроизведения. В evidence укажите конкретные наблюдения, например HTTP-код и изменение числа строк. Не включайте токены. Пропуски не засчитывайте как успех. Для неподтверждённой внешней интеграции используйте blocked и отдельно опишите результат заглушки.

```json
{"issue":86,"branch":"chore/86-postgresql","checks":[{"check_id":"86-1","status":"skipped","mode":"static","evidence":"Проверка ещё не выполнена"}]}
```
