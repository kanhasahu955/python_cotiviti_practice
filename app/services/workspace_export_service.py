"""Export a workspace folder subtree (DB) to ZIP or to a local directory."""

from __future__ import annotations

import io
import zipfile
from pathlib import Path

from models.workspace_node import WorkspaceNode


def find_folder_matching_suggestion(nodes: list[WorkspaceNode], suggestion: str) -> WorkspaceNode | None:
    """Pick the folder whose path or name matches the interview suggestion string."""
    sug = suggestion.strip()
    if not sug:
        return None
    folders = [n for n in nodes if n.is_folder]
    exact = [n for n in folders if n.materialized_path == sug]
    if len(exact) == 1:
        return exact[0]
    if len(exact) > 1:
        return min(exact, key=lambda x: len(x.materialized_path))
    by_name = [n for n in folders if n.name == sug or n.materialized_path.endswith("/" + sug)]
    if not by_name:
        return None
    return min(by_name, key=lambda x: len(x.materialized_path))


def _nodes_under_root(nodes: list[WorkspaceNode], root_path: str) -> list[WorkspaceNode]:
    prefix = root_path.rstrip("/")
    out: list[WorkspaceNode] = []
    for n in nodes:
        p = n.materialized_path
        if p == prefix or p.startswith(prefix + "/"):
            out.append(n)
    return out


def build_zip_for_subtree(
    nodes: list[WorkspaceNode],
    root: WorkspaceNode,
    *,
    archive_root_name: str | None = None,
) -> bytes:
    """ZIP bytes: one top-level folder (archive_root_name) mirroring files under root."""
    root_path = root.materialized_path
    top = (archive_root_name or root.name or "workspace").strip().replace("\\", "/")
    if ".." in top or "/" in top:
        top = "workspace_export"

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        subset = _nodes_under_root(nodes, root_path)
        for n in subset:
            if n.is_folder:
                continue
            rel = n.materialized_path[len(root_path) :].lstrip("/")
            arc = f"{top}/{rel}" if rel else f"{top}/{n.name}"
            body = n.content or ""
            zf.writestr(arc, body)
        if not any(not n.is_folder for n in subset):
            zf.writestr(f"{top}/.gitkeep", "")
    return buf.getvalue()


def write_subtree_to_directory(
    nodes: list[WorkspaceNode],
    root: WorkspaceNode,
    dest_parent: Path,
) -> Path:
    """
    Write folder tree under dest_parent / root.name.
    dest_parent must already exist and be a directory (e.g. user-selected parent on the server).
    """
    dest_parent = dest_parent.expanduser().resolve(strict=False)
    if not dest_parent.is_dir():
        raise ValueError("Destination must be an existing directory on this machine.")

    top = (dest_parent / root.name).resolve()
    try:
        top.relative_to(dest_parent.resolve())
    except ValueError as e:
        raise ValueError("Export path must stay inside the chosen directory.") from e

    root_path = root.materialized_path
    subset = _nodes_under_root(nodes, root_path)
    files = [n for n in subset if not n.is_folder]
    top.mkdir(parents=True, exist_ok=True)

    for n in files:
        rel = n.materialized_path[len(root_path) :].lstrip("/")
        target = (top / rel).resolve() if rel else (top / n.name).resolve()
        try:
            target.relative_to(top.resolve())
        except ValueError as e:
            raise ValueError("Invalid file path in workspace.") from e
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(n.content or "", encoding="utf-8")

    return top
