#!/usr/bin/env python3
"""Git-style three-way bidirectional sync between local 测控电路 folder and Google Drive."""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import os
import sys
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

DEFAULT_LOCAL = Path(r"D:\存储\课程资料\测控电路")
DEFAULT_CLOUD = Path(r"G:\我的云端硬盘\Gemini_Sync\测控电路")
DEFAULT_DRIVE_ROOT = Path(r"G:\我的云端硬盘")

EXCLUDE_DIRS = {
    ".git",
    ".obsidian",
    ".agents",
    ".codex-remote-attachments",
    ".drive_sync",
    "tmp",
    "node_modules",
    "build",
    "dist",
    "__pycache__",
    ".vscode",
    ".idea",
}
EXCLUDE_DIRS_LOWER = {d.lower() for d in EXCLUDE_DIRS}

EXCLUDE_FILE_PATTERNS = [
    "*.tmp",
    "*.log",
    "*.bak",
    "~$*",
    "desktop.ini",
    "thumbs.db",
    "a_sync_to_drive.bat",
    "sync_drive.py",
]

MTIME_TOLERANCE = 2.5
CHUNK_SIZE = 1024 * 1024  # 1 MB
STATE_FLUSH_INTERVAL = 20

# Action constants
ACT_UNCHANGED = "UNCHANGED"
ACT_REFRESH_MTIME = "REFRESH_MTIME"
ACT_CONVERGED = "CONVERGED"
ACT_CLEANUP_STATE = "CLEANUP_STATE"

ACT_UPLOAD_NEW = "UPLOAD_NEW"
ACT_UPLOAD_UPDATE = "UPLOAD_UPDATE"
ACT_DOWNLOAD_NEW = "DOWNLOAD_NEW"
ACT_DOWNLOAD_UPDATE = "DOWNLOAD_UPDATE"
ACT_DELETE_CLOUD = "DELETE_CLOUD"
ACT_DELETE_LOCAL = "DELETE_LOCAL"

ACT_CONFLICT_BOTH_MODIFIED = "CONFLICT_BOTH_MODIFIED"
ACT_CONFLICT_BOTH_ADDED = "CONFLICT_BOTH_ADDED"
ACT_CONFLICT_DEL_LOCAL_MOD_CLOUD = "CONFLICT_DEL_LOCAL_MOD_CLOUD"
ACT_CONFLICT_MOD_LOCAL_DEL_CLOUD = "CONFLICT_MOD_LOCAL_DEL_CLOUD"

CONFLICT_ACTIONS = {
    ACT_CONFLICT_BOTH_MODIFIED,
    ACT_CONFLICT_BOTH_ADDED,
    ACT_CONFLICT_DEL_LOCAL_MOD_CLOUD,
    ACT_CONFLICT_MOD_LOCAL_DEL_CLOUD,
}

ACTION_LABELS = {
    ACT_UPLOAD_NEW: "上传新建",
    ACT_UPLOAD_UPDATE: "上传更新",
    ACT_DOWNLOAD_NEW: "下载新建",
    ACT_DOWNLOAD_UPDATE: "下载更新",
    ACT_DELETE_CLOUD: "删除云端",
    ACT_DELETE_LOCAL: "删除本地",
    ACT_CONFLICT_BOTH_MODIFIED: "冲突(双端均修改)",
    ACT_CONFLICT_BOTH_ADDED: "冲突(双端均有且内容不同)",
    ACT_CONFLICT_DEL_LOCAL_MOD_CLOUD: "冲突(本地已删/云端已改)",
    ACT_CONFLICT_MOD_LOCAL_DEL_CLOUD: "冲突(本地已改/云端已删)",
}


@dataclass
class FileMeta:
    rel: str
    path: Path
    size: int
    mtime: float
    sha256: Optional[str] = None


@dataclass
class SyncItem:
    key: str
    rel: str
    action: str
    local: Optional[FileMeta]
    cloud: Optional[FileMeta]
    base: Optional[dict]
    resolved_sha: Optional[str] = None


def configure_console() -> None:
    """Ensure UTF-8 output on Windows consoles without crashing on unencodable chars."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def format_size(num_bytes: int) -> str:
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024.0 or unit == "TB":
            if unit == "B":
                return f"{int(size)} B"
            return f"{size:.2f} {unit}"
        size /= 1024.0
    return f"{num_bytes} B"


def format_time(ts: float) -> str:
    return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S")


def is_excluded_file(filename: str) -> bool:
    name_lower = filename.lower()
    return any(fnmatch.fnmatch(name_lower, pat) for pat in EXCLUDE_FILE_PATTERNS)


def scan_tree(root: Path) -> Dict[str, FileMeta]:
    """Scan a directory tree into a dict keyed by lowercase POSIX relative path."""
    result: Dict[str, FileMeta] = {}
    if not root.exists():
        return result

    stack: List[Tuple[Path, str]] = [(root, "")]
    while stack:
        current_dir, rel_prefix = stack.pop()
        try:
            with os.scandir(current_dir) as it:
                entries = list(it)
        except OSError as exc:
            print(f"[警告] 无法读取目录 {current_dir}: {exc}", file=sys.stderr)
            continue

        for entry in entries:
            name = entry.name
            try:
                if entry.is_symlink():
                    continue
                if entry.is_dir(follow_symlinks=False):
                    if name.lower() in EXCLUDE_DIRS_LOWER:
                        continue
                    next_rel = f"{rel_prefix}/{name}" if rel_prefix else name
                    stack.append((Path(entry.path), next_rel))
                elif entry.is_file(follow_symlinks=False):
                    if is_excluded_file(name):
                        continue
                    st = entry.stat(follow_symlinks=False)
                    rel = f"{rel_prefix}/{name}" if rel_prefix else name
                    result[rel.lower()] = FileMeta(
                        rel=rel,
                        path=Path(entry.path),
                        size=st.st_size,
                        mtime=st.st_mtime,
                    )
            except OSError as exc:
                print(f"[警告] 跳过无法访问的项目 {entry.path}: {exc}", file=sys.stderr)
    return result


def compute_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(CHUNK_SIZE)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def ensure_sha256(meta: FileMeta) -> str:
    if meta.sha256 is None:
        meta.sha256 = compute_sha256(meta.path)
    return meta.sha256


def stat_matches(meta: FileMeta, base: dict, side_key: str) -> bool:
    base_mtime = base.get(side_key)
    if base_mtime is None:
        return False
    return (
        meta.size == base.get("size")
        and abs(meta.mtime - float(base_mtime)) <= MTIME_TOLERANCE
    )


def classify_item(
    key: str,
    local: Optional[FileMeta],
    cloud: Optional[FileMeta],
    base: Optional[dict],
) -> SyncItem:
    rel = (
        local.rel
        if local is not None
        else (cloud.rel if cloud is not None else str(base["rel"]))
    )

    if base is None:
        if local is not None and cloud is None:
            return SyncItem(key, rel, ACT_UPLOAD_NEW, local, None, None)
        if cloud is not None and local is None:
            return SyncItem(key, rel, ACT_DOWNLOAD_NEW, None, cloud, None)
        assert local is not None and cloud is not None
        local_sha = ensure_sha256(local)
        cloud_sha = ensure_sha256(cloud)
        if local_sha == cloud_sha:
            return SyncItem(
                key, rel, ACT_CONVERGED, local, cloud, None, resolved_sha=local_sha
            )
        return SyncItem(key, rel, ACT_CONFLICT_BOTH_ADDED, local, cloud, None)

    # Baseline exists
    base_sha = str(base["sha256"])

    if local is None and cloud is None:
        return SyncItem(key, rel, ACT_CLEANUP_STATE, None, None, base)

    if local is not None and cloud is None:
        if stat_matches(local, base, "local_mtime"):
            return SyncItem(key, rel, ACT_DELETE_LOCAL, local, None, base)
        local_sha = ensure_sha256(local)
        if local_sha == base_sha:
            return SyncItem(key, rel, ACT_DELETE_LOCAL, local, None, base)
        return SyncItem(key, rel, ACT_CONFLICT_MOD_LOCAL_DEL_CLOUD, local, None, base)

    if cloud is not None and local is None:
        if stat_matches(cloud, base, "cloud_mtime"):
            return SyncItem(key, rel, ACT_DELETE_CLOUD, None, cloud, base)
        cloud_sha = ensure_sha256(cloud)
        if cloud_sha == base_sha:
            return SyncItem(key, rel, ACT_DELETE_CLOUD, None, cloud, base)
        return SyncItem(key, rel, ACT_CONFLICT_DEL_LOCAL_MOD_CLOUD, None, cloud, base)

    # Both local and cloud exist, and baseline exists
    assert local is not None and cloud is not None
    local_stat_same = stat_matches(local, base, "local_mtime")
    cloud_stat_same = stat_matches(cloud, base, "cloud_mtime")

    if local_stat_same and cloud_stat_same:
        return SyncItem(key, rel, ACT_UNCHANGED, local, cloud, base, resolved_sha=base_sha)

    local_changed = False
    if not local_stat_same:
        local_sha = ensure_sha256(local)
        local_changed = local_sha != base_sha

    cloud_changed = False
    if not cloud_stat_same:
        cloud_sha = ensure_sha256(cloud)
        cloud_changed = cloud_sha != base_sha

    if not local_changed and not cloud_changed:
        return SyncItem(
            key, rel, ACT_REFRESH_MTIME, local, cloud, base, resolved_sha=base_sha
        )
    if local_changed and not cloud_changed:
        return SyncItem(key, rel, ACT_UPLOAD_UPDATE, local, cloud, base)
    if cloud_changed and not local_changed:
        return SyncItem(key, rel, ACT_DOWNLOAD_UPDATE, local, cloud, base)

    # Both changed
    local_sha = ensure_sha256(local)
    cloud_sha = ensure_sha256(cloud)
    if local_sha == cloud_sha:
        return SyncItem(
            key, rel, ACT_CONVERGED, local, cloud, base, resolved_sha=local_sha
        )
    return SyncItem(key, rel, ACT_CONFLICT_BOTH_MODIFIED, local, cloud, base)


def load_state(state_file: Path) -> Tuple[dict, Dict[str, dict]]:
    if not state_file.exists():
        return {"version": 1, "files": {}}, {}
    with open(state_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    raw_files = data.get("files", {})
    normalized: Dict[str, dict] = {}
    for k, v in raw_files.items():
        normalized[k.lower()] = v
    return data, normalized


def save_state(
    state_file: Path,
    local_dir: Path,
    cloud_dir: Path,
    files_state: Dict[str, dict],
) -> None:
    state_file.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "version": 1,
        "local_dir": str(local_dir),
        "cloud_dir": str(cloud_dir),
        "updated_at": datetime.now().isoformat(timespec="seconds"),
        "files": dict(sorted(files_state.items(), key=lambda kv: kv[0])),
    }
    tmp_file = state_file.with_suffix(".json.tmp")
    with open(tmp_file, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    os.replace(tmp_file, state_file)


def copy_and_hash(src: Path, dst: Path, retries: int = 2, wait_sec: float = 2.0) -> str:
    """Stream-copy src -> dst via temp file while computing SHA-256, preserving mtime."""
    last_err: Optional[Exception] = None
    for attempt in range(retries + 1):
        tmp_dst = dst.with_name(f".{dst.name}.sync_tmp")
        try:
            dst.parent.mkdir(parents=True, exist_ok=True)
            src_stat = src.stat()
            h = hashlib.sha256()
            with open(src, "rb") as rf, open(tmp_dst, "wb") as wf:
                while True:
                    chunk = rf.read(CHUNK_SIZE)
                    if not chunk:
                        break
                    h.update(chunk)
                    wf.write(chunk)
            os.utime(tmp_dst, (src_stat.st_atime, src_stat.st_mtime))
            os.replace(tmp_dst, dst)
            return h.hexdigest()
        except (PermissionError, OSError) as exc:
            last_err = exc
            if tmp_dst.exists():
                try:
                    tmp_dst.unlink()
                except OSError:
                    pass
            if attempt < retries:
                time.sleep(wait_sec)
            else:
                raise
    assert last_err is not None
    raise last_err


def backup_to_trash(
    src: Path, trash_session_dir: Path, bucket: str, rel: str
) -> Path:
    """Move a file to the timestamped trash folder before deleting/overwriting."""
    target = trash_session_dir / bucket / Path(*rel.split("/"))
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        stem = target.stem
        suffix = target.suffix
        idx = 1
        while True:
            candidate = target.with_name(f"{stem}_{idx}{suffix}")
            if not candidate.exists():
                target = candidate
                break
            idx += 1
    try:
        os.replace(src, target)
    except OSError:
        # Cross-volume move (e.g., G: -> D:) falls back to copy + unlink
        copy_and_hash(src, target)
        src.unlink()
    return target


def cleanup_empty_dirs(root: Path, deleted_rels: Iterable[str]) -> None:
    """Remove empty directories left behind by deletions without touching root."""
    dirs_to_check = set()
    root_resolved = root.resolve()
    for rel in deleted_rels:
        parent = (root / Path(*rel.split("/"))).parent
        while parent != root:
            try:
                if parent.resolve() == root_resolved:
                    break
            except OSError:
                break
            dirs_to_check.add(parent)
            parent = parent.parent

    for d in sorted(dirs_to_check, key=lambda p: len(p.parts), reverse=True):
        try:
            if d.is_dir() and not any(d.iterdir()):
                d.rmdir()
        except OSError:
            pass


def print_category(
    title: str,
    items: List[SyncItem],
    always_full: bool = False,
    verbose: bool = False,
) -> None:
    if not items:
        return
    total_bytes = sum(
        (it.local.size if it.local else (it.cloud.size if it.cloud else 0))
        for it in items
    )
    print(f"\n[{title}] 共 {len(items)} 个 ({format_size(total_bytes)}):")
    limit = len(items) if (always_full or verbose) else 20
    for it in items[:limit]:
        if it.action in CONFLICT_ACTIONS:
            l_info = (
                f"本地 {format_size(it.local.size)} @ {format_time(it.local.mtime)}"
                if it.local
                else "本地 已删除"
            )
            c_info = (
                f"云端 {format_size(it.cloud.size)} @ {format_time(it.cloud.mtime)}"
                if it.cloud
                else "云端 已删除"
            )
            print(f"  ! {it.rel}  [{ACTION_LABELS[it.action]} | {l_info} | {c_info}]")
        else:
            size = it.local.size if it.local else (it.cloud.size if it.cloud else 0)
            print(f"  - {it.rel} ({format_size(size)})")
    if len(items) > limit:
        print(f"  ... 其余 {len(items) - limit} 个文件（可加 --verbose 查看全部）")


def prompt_conflict_choice(
    item: SyncItem, idx: int, total: int, both_exist: bool
) -> str:
    l_desc = (
        f"{format_size(item.local.size)} | 修改时间 {format_time(item.local.mtime)}"
        if item.local
        else "已删除"
    )
    c_desc = (
        f"{format_size(item.cloud.size)} | 修改时间 {format_time(item.cloud.mtime)}"
        if item.cloud
        else "已删除"
    )
    print(f"\n--- 冲突 [{idx}/{total}]: {item.rel} ---")
    print(f"  类型: {ACTION_LABELS[item.action]}")
    print(f"  本地: {l_desc}")
    print(f"  云端: {c_desc}")
    if both_exist:
        print(
            "  选项: [L]保留本地  [C]保留云端  [B]两份都保留  [S]跳过"
            "  (加 A 应用于全部剩余冲突，如 LA/CA/BA/SA)"
        )
        valid = {"l", "la", "c", "ca", "b", "ba", "s", "sa"}
    else:
        print(
            "  选项: [L]以本地为准  [C]以云端为准  [S]跳过"
            "  (加 A 应用于全部剩余冲突，如 LA/CA/SA)"
        )
        valid = {"l", "la", "c", "ca", "s", "sa"}

    while True:
        try:
            ans = input("请选择操作 [默认 S]: ").strip().lower()
        except EOFError:
            return "s"
        if ans == "":
            return "s"
        if ans in valid:
            return ans
        print("  输入无效，请重新选择。")


def make_conflict_rel(rel: str, timestamp: str, local_dir: Path, cloud_dir: Path) -> str:
    p = Path(*rel.split("/"))
    parent = p.parent
    stem = p.stem
    suffix = p.suffix
    idx = 0
    while True:
        tag = f".cloud_conflict_{timestamp}" + (f"_{idx}" if idx > 0 else "")
        candidate_name = f"{stem}{tag}{suffix}"
        candidate = (parent / candidate_name) if str(parent) != "." else Path(candidate_name)
        cand_posix = candidate.as_posix()
        if not (local_dir / candidate).exists() and not (cloud_dir / candidate).exists():
            return cand_posix
        idx += 1


def record_state(
    files_state: Dict[str, dict],
    key: str,
    rel: str,
    local_path: Path,
    cloud_path: Path,
    sha256: str,
) -> None:
    l_st = local_path.stat()
    c_st = cloud_path.stat()
    files_state[key] = {
        "rel": rel,
        "size": l_st.st_size,
        "local_mtime": l_st.st_mtime,
        "cloud_mtime": c_st.st_mtime,
        "sha256": sha256,
    }


def validate_roots(
    local_dir: Path, cloud_dir: Path, base_files: Dict[str, dict]
) -> Optional[str]:
    if not local_dir.is_dir():
        return f"[错误] 找不到本地目录：{local_dir}"

    if cloud_dir == DEFAULT_CLOUD or (
        cloud_dir.drive.lower() == DEFAULT_DRIVE_ROOT.drive.lower()
        and str(cloud_dir).lower().startswith(str(DEFAULT_DRIVE_ROOT).lower())
    ):
        if not DEFAULT_DRIVE_ROOT.is_dir():
            return (
                f"[错误] 未检测到 Google Drive（{DEFAULT_DRIVE_ROOT}），"
                "请先启动 Google Drive 桌面端！"
            )
    elif cloud_dir.drive:
        drive_root = Path(cloud_dir.drive + "\\")
        if not drive_root.is_dir():
            return f"[错误] 目标盘符不存在：{drive_root}"

    if len(base_files) > 0 and not cloud_dir.exists():
        return (
            f"[错误] 检测到已有同步基线（{len(base_files)} 个文件），"
            f"但云端目标目录不存在：{cloud_dir}\n"
            "为防止误删本地文件，已中止同步。请检查云盘是否已挂载或路径是否正确。"
        )
    return None


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="像 Git 一样的三方检测双向同步工具（本地 测控电路 <-> Google Drive）"
    )
    parser.add_argument(
        "--status",
        "--dry-run",
        dest="status",
        action="store_true",
        help="仅扫描并显示双端差异（类似 git status），不修改任何文件或状态",
    )
    parser.add_argument(
        "-y",
        "--yes",
        action="store_true",
        help="跳过执行前确认提示（遇到未指定策略的冲突时在非交互模式下默认跳过）",
    )
    parser.add_argument(
        "--conflict",
        choices=["ask", "local", "cloud", "keep-both", "skip"],
        default=None,
        help="冲突处理策略：ask(逐条询问)、local(保留本地)、cloud(保留云端)、keep-both(两份都保留)、skip(跳过)",
    )
    parser.add_argument("--local", type=Path, default=DEFAULT_LOCAL, help="本地目录路径")
    parser.add_argument("--cloud", type=Path, default=DEFAULT_CLOUD, help="云端目录路径")
    parser.add_argument(
        "--state-dir",
        type=Path,
        default=None,
        help="状态与回收备份目录（默认在本地目录下的 .drive_sync）",
    )
    parser.add_argument(
        "-v", "--verbose", action="store_true", help="显示所有变更文件完整列表"
    )
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    configure_console()
    args = parse_args(argv)

    local_dir = args.local
    cloud_dir = args.cloud
    state_dir = args.state_dir if args.state_dir is not None else (local_dir / ".drive_sync")
    state_file = state_dir / "state.json"

    _, base_files = load_state(state_file)
    err = validate_roots(local_dir, cloud_dir, base_files)
    if err:
        print(err, file=sys.stderr)
        return 1

    print(f"本地目录: {local_dir}")
    print(f"云端目录: {cloud_dir}")
    print("正在扫描双端文件并比对基线状态...")

    local_files = scan_tree(local_dir)
    cloud_files = scan_tree(cloud_dir)
    all_keys = sorted(set(local_files) | set(cloud_files) | set(base_files))

    buckets: Dict[str, List[SyncItem]] = {
        ACT_UPLOAD_NEW: [],
        ACT_UPLOAD_UPDATE: [],
        ACT_DOWNLOAD_NEW: [],
        ACT_DOWNLOAD_UPDATE: [],
        ACT_DELETE_CLOUD: [],
        ACT_DELETE_LOCAL: [],
        ACT_CONFLICT_BOTH_MODIFIED: [],
        ACT_CONFLICT_BOTH_ADDED: [],
        ACT_CONFLICT_DEL_LOCAL_MOD_CLOUD: [],
        ACT_CONFLICT_MOD_LOCAL_DEL_CLOUD: [],
        ACT_CONVERGED: [],
        ACT_REFRESH_MTIME: [],
        ACT_CLEANUP_STATE: [],
        ACT_UNCHANGED: [],
    }

    for key in all_keys:
        item = classify_item(
            key,
            local_files.get(key),
            cloud_files.get(key),
            base_files.get(key),
        )
        buckets[item.action].append(item)

    visible_actions = (
        buckets[ACT_UPLOAD_NEW]
        + buckets[ACT_UPLOAD_UPDATE]
        + buckets[ACT_DOWNLOAD_NEW]
        + buckets[ACT_DOWNLOAD_UPDATE]
        + buckets[ACT_DELETE_CLOUD]
        + buckets[ACT_DELETE_LOCAL]
    )
    conflicts = (
        buckets[ACT_CONFLICT_BOTH_MODIFIED]
        + buckets[ACT_CONFLICT_BOTH_ADDED]
        + buckets[ACT_CONFLICT_DEL_LOCAL_MOD_CLOUD]
        + buckets[ACT_CONFLICT_MOD_LOCAL_DEL_CLOUD]
    )

    state_housekeeping = (
        buckets[ACT_CONVERGED]
        + buckets[ACT_REFRESH_MTIME]
        + buckets[ACT_CLEANUP_STATE]
    )

    if not visible_actions and not conflicts:
        if not args.status and state_housekeeping:
            files_state = dict(base_files)
            for it in buckets[ACT_CONVERGED] + buckets[ACT_REFRESH_MTIME]:
                assert it.local is not None and it.cloud is not None and it.resolved_sha
                files_state[it.key] = {
                    "rel": it.rel,
                    "size": it.local.size,
                    "local_mtime": it.local.mtime,
                    "cloud_mtime": it.cloud.mtime,
                    "sha256": it.resolved_sha,
                }
            for it in buckets[ACT_CLEANUP_STATE]:
                files_state.pop(it.key, None)
            save_state(state_file, local_dir, cloud_dir, files_state)
        print("\n双端已完全一致，无需同步。")
        return 0

    print("\n================ 同步变更预览 (类似 git status) ================")
    for act in (
        ACT_UPLOAD_NEW,
        ACT_UPLOAD_UPDATE,
        ACT_DOWNLOAD_NEW,
        ACT_DOWNLOAD_UPDATE,
        ACT_DELETE_CLOUD,
        ACT_DELETE_LOCAL,
    ):
        always_full = act in (ACT_DELETE_CLOUD, ACT_DELETE_LOCAL)
        print_category(ACTION_LABELS[act], buckets[act], always_full=always_full, verbose=args.verbose)
    if conflicts:
        print_category("存在冲突 (需处理)", conflicts, always_full=True, verbose=True)
    print("================================================================")

    if args.status:
        print("\n[状态预览模式] 未执行任何文件改动或状态更新。")
        return 0

    # Resolve conflict policy
    conflict_mode = args.conflict
    if conflict_mode is None:
        if args.yes and not sys.stdin.isatty():
            conflict_mode = "skip"
        else:
            conflict_mode = "ask"
    elif conflict_mode == "ask" and not sys.stdin.isatty():
        print("[提示] 当前为非交互终端，未指定策略的冲突将自动跳过。")
        conflict_mode = "skip"

    # Execution plan: list of (mode, SyncItem)
    # mode: upload | download | delete_cloud | delete_local | keep_both | skip
    exec_plan: List[Tuple[str, SyncItem]] = []
    for it in buckets[ACT_UPLOAD_NEW] + buckets[ACT_UPLOAD_UPDATE]:
        exec_plan.append(("upload", it))
    for it in buckets[ACT_DOWNLOAD_NEW] + buckets[ACT_DOWNLOAD_UPDATE]:
        exec_plan.append(("download", it))
    for it in buckets[ACT_DELETE_CLOUD]:
        exec_plan.append(("delete_cloud", it))
    for it in buckets[ACT_DELETE_LOCAL]:
        exec_plan.append(("delete_local", it))

    sticky_choice: Optional[str] = None
    if conflicts:
        for idx, it in enumerate(conflicts, start=1):
            both_exist = it.local is not None and it.cloud is not None
            if conflict_mode == "local":
                choice = "l"
            elif conflict_mode == "cloud":
                choice = "c"
            elif conflict_mode == "keep-both":
                choice = "b"
            elif conflict_mode == "skip":
                choice = "s"
            else:
                if sticky_choice is not None:
                    choice = sticky_choice
                else:
                    ans = prompt_conflict_choice(it, idx, len(conflicts), both_exist)
                    if len(ans) == 2 and ans.endswith("a"):
                        choice = ans[0]
                        sticky_choice = choice
                    else:
                        choice = ans

            if choice == "l":
                exec_plan.append(("upload" if it.local is not None else "delete_cloud", it))
            elif choice == "c":
                exec_plan.append(("download" if it.cloud is not None else "delete_local", it))
            elif choice == "b":
                if both_exist:
                    exec_plan.append(("keep_both", it))
                elif it.local is not None:
                    exec_plan.append(("upload", it))
                elif it.cloud is not None:
                    exec_plan.append(("download", it))
            else:
                exec_plan.append(("skip", it))

    will_delete_or_overwrite = any(
        m in ("delete_cloud", "delete_local", "download")
        and (
            (m == "delete_cloud")
            or (m == "delete_local")
            or (m == "download" and it.local is not None)
        )
        for m, it in exec_plan
    )

    if not args.yes:
        if will_delete_or_overwrite:
            print(f"\n[安全提示] 被删除或被覆盖的旧文件会自动备份到：{state_dir / 'trash'}")
        try:
            confirm = input("确认执行以上同步操作？[y/N]: ").strip().lower()
        except EOFError:
            confirm = "n"
        if confirm not in ("y", "yes"):
            print("已取消同步，未修改任何文件。")
            return 0

    cloud_dir.mkdir(parents=True, exist_ok=True)
    files_state = dict(base_files)

    # Apply housekeeping state updates now that execution has started
    for it in buckets[ACT_CONVERGED] + buckets[ACT_REFRESH_MTIME]:
        assert it.local is not None and it.cloud is not None and it.resolved_sha
        files_state[it.key] = {
            "rel": it.rel,
            "size": it.local.size,
            "local_mtime": it.local.mtime,
            "cloud_mtime": it.cloud.mtime,
            "sha256": it.resolved_sha,
        }
    for it in buckets[ACT_CLEANUP_STATE]:
        files_state.pop(it.key, None)

    session_ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    trash_session_dir = state_dir / "trash" / session_ts

    actionable = [(m, it) for m, it in exec_plan if m != "skip"]
    skipped_count = sum(1 for m, _ in exec_plan if m == "skip")
    success_count = 0
    failed_count = 0
    deleted_local_rels: List[str] = []
    deleted_cloud_rels: List[str] = []

    try:
        total_ops = len(actionable)
        for idx, (mode, it) in enumerate(actionable, start=1):
            rel_parts = Path(*it.rel.split("/"))
            local_path = local_dir / rel_parts
            cloud_path = cloud_dir / rel_parts
            try:
                if mode == "upload":
                    print(f"[{idx}/{total_ops}] 上传: {it.rel}")
                    sha = copy_and_hash(local_path, cloud_path)
                    record_state(files_state, it.key, it.rel, local_path, cloud_path, sha)
                elif mode == "download":
                    print(f"[{idx}/{total_ops}] 下载: {it.rel}")
                    if local_path.exists():
                        backup_to_trash(
                            local_path, trash_session_dir, "local_overwritten", it.rel
                        )
                    sha = copy_and_hash(cloud_path, local_path)
                    record_state(files_state, it.key, it.rel, local_path, cloud_path, sha)
                elif mode == "delete_cloud":
                    print(f"[{idx}/{total_ops}] 删除云端(已备份): {it.rel}")
                    if cloud_path.exists():
                        backup_to_trash(
                            cloud_path, trash_session_dir, "cloud_deleted", it.rel
                        )
                        deleted_cloud_rels.append(it.rel)
                    files_state.pop(it.key, None)
                elif mode == "delete_local":
                    print(f"[{idx}/{total_ops}] 删除本地(已备份): {it.rel}")
                    if local_path.exists():
                        backup_to_trash(
                            local_path, trash_session_dir, "local_deleted", it.rel
                        )
                        deleted_local_rels.append(it.rel)
                    files_state.pop(it.key, None)
                elif mode == "keep_both":
                    conflict_rel = make_conflict_rel(
                        it.rel, session_ts, local_dir, cloud_dir
                    )
                    conflict_parts = Path(*conflict_rel.split("/"))
                    conflict_local = local_dir / conflict_parts
                    conflict_cloud = cloud_dir / conflict_parts
                    print(
                        f"[{idx}/{total_ops}] 两份保留: {it.rel} -> 云端版本另存为 {conflict_rel}"
                    )
                    c_sha = copy_and_hash(cloud_path, conflict_local)
                    copy_and_hash(conflict_local, conflict_cloud)
                    record_state(
                        files_state,
                        conflict_rel.lower(),
                        conflict_rel,
                        conflict_local,
                        conflict_cloud,
                        c_sha,
                    )
                    l_sha = copy_and_hash(local_path, cloud_path)
                    record_state(files_state, it.key, it.rel, local_path, cloud_path, l_sha)

                success_count += 1
            except Exception as exc:
                failed_count += 1
                print(f"  [失败] {it.rel}: {exc}", file=sys.stderr)

            if idx % STATE_FLUSH_INTERVAL == 0:
                save_state(state_file, local_dir, cloud_dir, files_state)

        if deleted_local_rels:
            cleanup_empty_dirs(local_dir, deleted_local_rels)
        if deleted_cloud_rels:
            cleanup_empty_dirs(cloud_dir, deleted_cloud_rels)
    except KeyboardInterrupt:
        print("\n[中断] 收到中止信号，正在保存已完成部分的同步状态...", file=sys.stderr)
        return 130
    finally:
        save_state(state_file, local_dir, cloud_dir, files_state)

    print("\n================ 同步完成 ================")
    print(f"成功: {success_count} | 跳过冲突: {skipped_count} | 失败: {failed_count}")
    if trash_session_dir.exists():
        print(f"回收备份位置: {trash_session_dir}")
    if cloud_dir == DEFAULT_CLOUD:
        print("Google Drive 桌面端正在后台自动同步云端变更。")
    return 1 if failed_count > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
