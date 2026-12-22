"""Read project issues from a configured GitLab-compatible API."""
import os
from datetime import datetime, timezone
from urllib.parse import quote, urlsplit

import httpx

from models import Todo


async def load_issues(url, token):
    allowed = os.getenv("TODO_GITLAB_HOSTS", "gitlab.com").lower().split(",")
    try:
        project = urlsplit(url.strip())
    except ValueError:
        raise ValueError("Некорректный URL проекта") from None
    path = project.path.strip("/").removesuffix(".git")
    if (project.scheme != "https" or project.netloc.lower() not in allowed
            or not project.hostname or project.username is not None
            or "/" not in path or project.query or project.fragment
            or any(part in ("", ".", "..") for part in path.split("/"))):
        raise ValueError("Укажите HTTPS-адрес проекта на разрешённом сервере")
    if not token.strip() or not token.isascii() or not token.isprintable():
        raise ValueError("Проверьте токен")
    endpoint = f"https://{project.netloc}/api/v4/projects/{quote(path, safe='')}/issues"
    tasks = []
    page = 1
    try:
        async with httpx.AsyncClient(timeout=15, follow_redirects=False) as client:
            while True:
                result = await client.get(endpoint, headers={"PRIVATE-TOKEN": token.strip()},
                                          params={"page": page, "per_page": 100, "state": "all"})
                result.raise_for_status()
                issues = result.json()
                if not isinstance(issues, list):
                    raise ValueError
                for issue in issues:
                    created = datetime.fromisoformat(issue["created_at"])
                    if created.tzinfo is None or not isinstance(issue["title"], str):
                        raise ValueError
                    details = issue.get("description")
                    if details is None:
                        details = ""
                    if not isinstance(details, str):
                        raise ValueError
                    tasks.append(Todo(title=issue["title"], details=details[:500],
                                      created_at=created.astimezone(timezone.utc).replace(tzinfo=None)))
                next_page = result.headers.get("X-Next-Page")
                if next_page == "" or (next_page is None and len(issues) < 100):
                    return tasks
                if next_page is not None and int(next_page) != page + 1:
                    raise ValueError
                page += 1
    except (httpx.HTTPError, KeyError, TypeError, ValueError, OverflowError) as error:
        raise ValueError("Импорт не выполнен. Проверьте проект, доступ и ответ сервера.") from error
