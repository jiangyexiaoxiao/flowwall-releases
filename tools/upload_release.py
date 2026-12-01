#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""把本地 out/*.exe 作为 Release 附件上传到本仓库。

前置：Release 已存在（tag = v<版本>）。缺 Release 时用 --create 自动建一个空壳。

用法：
    python tools/upload_release.py 1.6.1
    python tools/upload_release.py 1.0.0 1.1.0 1.2.0        # 批量
    python tools/upload_release.py 1.6.1 --create           # 缺 Release 时自动创建

凭据复用 ~/.git-credentials 里 github.com 那一行，不需要额外配置 token。
"""
import sys, os, json, base64, urllib.request, urllib.error, time

REPO = "jiangyexiaoxiao/flowwall-releases"
DEFAULT_OUT = r"F:\WorkBuddy工作专用\动态壁纸软件\out"
CRED = os.path.expanduser(r"~\.git-credentials")


def creds():
    for line in open(CRED, encoding="utf-8"):
        line = line.strip()
        if line.endswith("@github.com"):
            body = line[len("https://"):-len("@github.com")]
            u, _, p = body.partition(":")
            return u, p
    raise SystemExit("没有找到 github.com 的凭据")


U, P = creds()
AUTH = base64.b64encode(("%s:%s" % (U, P)).encode()).decode()
HDR = {"Authorization": "Basic " + AUTH, "Accept": "application/vnd.github+json"}


def api(path, data=None, method=None):
    req = urllib.request.Request(
        "https://api.github.com" + path,
        data=json.dumps(data).encode() if data else None,
        headers={**HDR, "Content-Type": "application/json"},
        method=method,
    )
    try:
        return json.load(urllib.request.urlopen(req))
    except urllib.error.HTTPError as e:
        raise SystemExit("API %s -> %s %s" % (path, e.code, e.read().decode()[:300]))


def find_release(tag):
    for r in api("/repos/%s/releases?per_page=100" % REPO):
        if r["tag_name"] == tag:
            return r
    return None


def exe_path(ver):
    if ver == "1.0.0":
        return os.path.join(DEFAULT_OUT, "FlowWall-Setup-1.0.0.exe")
    return os.path.join(DEFAULT_OUT, "动态壁纸桌面布局-将夜萧萧-%s.exe" % ver)


def upload(ver, create=False):
    tag = "v" + ver
    exe = exe_path(ver)
    if not os.path.exists(exe):
        return "MISSING %s" % exe
    size = os.path.getsize(exe)
    name = "FlowWall-%s.exe" % ver

    rel = find_release(tag)
    if rel is None:
        if not create:
            return "NO_RELEASE %s（加 --create 自动建）" % tag
        rel = api("/repos/%s/releases" % REPO, {
            "tag_name": tag, "name": tag, "body": "待补说明。", "draft": False, "prerelease": False})
        print("  已创建 Release %s id=%s" % (tag, rel["id"]), flush=True)

    for a in rel.get("assets", []):
        if a["name"] == name:
            return "EXISTS %s（%.1f MB，跳过）" % (name, a["size"] / 1048576)

    url = "https://uploads.github.com/repos/%s/releases/%d/assets?name=%s" % (REPO, rel["id"], name)
    last = None
    for attempt in range(1, 5):
        t0 = time.time()
        try:
            with open(exe, "rb") as f:
                req = urllib.request.Request(url, data=f.read(), method="POST",
                                             headers={**HDR, "Content-Type": "application/octet-stream"})
                res = json.load(urllib.request.urlopen(req, timeout=1800))
            dt = max(time.time() - t0, 0.01)
            return "OK %s  %.1f MB / %.0fs (%.1f MB/s)\n     %s" % (
                res["name"], size / 1048576, dt, size / 1048576 / dt, res["browser_download_url"])
        except Exception as e:                      # 大文件上传常被中途掐断，重试即可
            last = e
            print("  ! 第 %d 次上传失败: %s" % (attempt, e), flush=True)
            time.sleep(3 * attempt)
    return "FAILED %s  最后一次: %s" % (name, last)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    create = "--create" in sys.argv
    for v in args or ["1.6.1"]:
        print(upload(v, create), flush=True)
