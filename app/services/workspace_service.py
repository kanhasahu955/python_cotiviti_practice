"""Build paths and orchestrate workspace CRUD (scoped per user)."""

from __future__ import annotations

from repositories.workspace_repository import WorkspaceRepository


def materialize_path(parent_path: str | None, name: str) -> str:
    name = name.strip().replace("\\", "/")
    if ".." in name or name.startswith("/"):
        raise ValueError("Invalid name.")
    if not parent_path:
        return name
    return f"{parent_path.rstrip('/')}/{name}"


def ensure_unique_path(
    practice_set_id: int,
    user_id: int,
    materialized_path: str,
    exclude_id: int | None = None,
) -> None:
    nodes = WorkspaceRepository.list_by_practice_set(practice_set_id, user_id)
    for n in nodes:
        if exclude_id and n.id == exclude_id:
            continue
        if n.materialized_path == materialized_path:
            raise ValueError(f"A node already exists at path: {materialized_path}")


def create_folder(*, user_id: int, practice_set_id: int, parent_id: int | None, name: str) -> int:
    parent_path = None
    if parent_id is not None:
        p = WorkspaceRepository.get_for_user(parent_id, user_id)
        if p is None or not p.is_folder:
            raise ValueError("Parent folder not found.")
        parent_path = p.materialized_path
    path = materialize_path(parent_path, name)
    if not path:
        raise ValueError("Folder name required.")
    ensure_unique_path(practice_set_id, user_id, path)
    return WorkspaceRepository.create(
        user_id=user_id,
        practice_set_id=practice_set_id,
        parent_id=parent_id,
        name=name.strip(),
        is_folder=True,
        materialized_path=path,
        content=None,
    )


def create_file(
    *,
    user_id: int,
    practice_set_id: int,
    parent_id: int | None,
    name: str,
    content: str = "",
    language: str = "python",
    display_title: str | None = None,
) -> int:
    if not name.strip():
        raise ValueError("File name required.")
    if "." not in name and language == "python":
        name = name.strip() + ".py"
    parent_path = None
    if parent_id is not None:
        p = WorkspaceRepository.get_for_user(parent_id, user_id)
        if p is None or not p.is_folder:
            raise ValueError("Parent folder not found.")
        parent_path = p.materialized_path
    path = materialize_path(parent_path, name)
    ensure_unique_path(practice_set_id, user_id, path)
    return WorkspaceRepository.create(
        user_id=user_id,
        practice_set_id=practice_set_id,
        parent_id=parent_id,
        name=name.strip(),
        is_folder=False,
        materialized_path=path,
        content=content,
        language=language,
        display_title=display_title,
    )


def list_folder_choices(practice_set_id: int, user_id: int) -> list[tuple[int | None, str]]:
    rows = WorkspaceRepository.list_by_practice_set(practice_set_id, user_id)
    folders = sorted(
        [(r.id, r.materialized_path) for r in rows if r.is_folder],
        key=lambda x: x[1],
    )
    out: list[tuple[int | None, str]] = [(None, "📁 (root)")]
    for fid, path in folders:
        out.append((fid, f"📁 {path}"))
    return out
