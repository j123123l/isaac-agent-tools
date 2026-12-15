"""把 marketplace.json 內 git-subdir 外掛的 sha 更新到上游分支最新版。

只有 skills 資料夾內容真的變了才換 sha。上游目錄結構若改變（宣告的路徑
找不到任何 SKILL.md），就以錯誤結束並保留舊 sha。
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath

MARKETPLACE = Path(__file__).resolve().parent.parent / ".claude-plugin" / "marketplace.json"


def git(repo, *args):
    return subprocess.run(
        ["git", "-C", repo, *args], check=True, capture_output=True, text=True, encoding="utf-8"
    ).stdout.strip()


def check(plugin):
    """回傳新的 sha；內容沒變則回傳 None。"""
    src = plugin["source"]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as repo:
        git(repo, "init", "-q")
        git(repo, "remote", "add", "origin", src["url"])
        fetch = ["fetch", "-q", "--depth", "1", "--filter=blob:none", "origin"]
        git(repo, *fetch, src["ref"])
        new = git(repo, "rev-parse", "FETCH_HEAD")
        if new == src["sha"]:
            return None
        files = git(repo, "ls-tree", "-r", "--name-only", new, src["path"]).splitlines()
        for rel in plugin["skills"]:
            base = PurePosixPath(src["path"]) / rel
            if not any(PurePosixPath(f).match(f"{base}/*/SKILL.md") for f in files):
                raise RuntimeError(f"{base} 底下找不到 <skill>/SKILL.md，上游結構可能改了")
        git(repo, *fetch, src["sha"])
        if git(repo, "rev-parse", f"{new}:{src['path']}") == git(repo, "rev-parse", f"{src['sha']}:{src['path']}"):
            return None
        return new


def main():
    data = json.loads(MARKETPLACE.read_text(encoding="utf-8"))
    failed = False
    for plugin in data["plugins"]:
        if not isinstance(plugin["source"], dict):
            continue
        try:
            new = check(plugin)
        except (RuntimeError, subprocess.CalledProcessError) as err:
            print(f"{plugin['name']}: 失敗，保留舊版：{getattr(err, 'stderr', None) or err}", file=sys.stderr)
            failed = True
            continue
        print(f"{plugin['name']}: {'已是最新' if new is None else plugin['source']['sha'][:12] + ' -> ' + new[:12]}")
        if new:
            plugin["source"]["sha"] = new
    MARKETPLACE.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
