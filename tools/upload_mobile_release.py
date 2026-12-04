#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""把安卓（动动妖妖灵）APK 作为 Release 附件上传到本仓库。

与 upload_release.py 的分工：那个管 Windows exe（FlowWall），这个管安卓 apk。
Release tag 命名 `mobile-v<版本>`，附件命名 `ddyyl-<版本>.apk`
（与包名 com.jiangyexiaoxiao.ddyyl 一致，避免中文文件名在下载 URL 里被转义）。

用法：
    python tools/upload_mobile_release.py 0.2.0 --create      # 缺 Release 自动创建
    python tools/upload_mobile_release.py 0.2.0 --verify-only # 只核对远端 size+digest

凭据复用 ~/.git-credentials 里 github.com 那一行。
"""
import sys, os, json, base64, urllib.request, urllib.error, time, hashlib

REPO = "jiangyexiaoxiao/flowwall-releases"
SRC_DIR = r"F:\WorkBuddy工作专用\手机动态壁纸\交付"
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


def local_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify(rel, name, path):
    """唯一可信的完整性判断：远端 asset 的 size 与 digest 必须等于本地。"""
    local_digest = local_sha256(path)
    for a in rel.get("assets", []):
        if a["name"] == name:
            remote_digest = (a.get("digest") or "").removeprefix("sha256:")
            ok_size = a["size"] == os.path.getsize(path)
            ok_digest = remote_digest == local_digest
            print("  远端 size %d / 本地 %d -> %s" % (a["size"], os.path.getsize(path), "OK" if ok_size else "FAIL"))
            print("  远端 digest %s / 本地 %s -> %s" % (remote_digest, local_digest, "OK" if ok_digest else "FAIL"))
            return ok_size and ok_digest
    print("  远端无附件 %s" % name)
    return False


def upload(ver, create=False):
    tag = "mobile-v" + ver
    apk = os.path.join(SRC_DIR, "动动妖妖灵-%s.apk" % ver)
    if not os.path.exists(apk):
        return "MISSING %s" % apk
    name = "ddyyl-%s.apk" % ver

    rel = find_release(tag)
    if rel is None:
        if not create:
            return "NO_RELEASE %s（加 --create 自动创建）" % tag
        rel = api("/repos/%s/releases" % REPO, {
            "tag_name": tag, "name": "动动妖妖灵 %s（安卓）" % ver,
            "body": "源码：jiangyexiaoxiao/FlowWall-Mobile @ mobile-v%s\n下载后请用 sha256 校验完整性。" % ver,
            "draft": False, "prerelease": False})
        print("  已创建 Release %s id=%s" % (tag, rel["id"]), flush=True)

    for a in rel.get("assets", []):
        if a["name"] == name:
            print("EXISTS %s（%.1f MB，跳过上传）" % (name, a["size"] / 1048576))
            return "VERIFY " + ("OK" if verify(rel, name, apk) else "FAIL")

    url = "https://uploads.github.com/repos/%s/releases/%d/assets?name=%s" % (REPO, rel["id"], name)
    last = None
    for attempt in range(1, 5):
        t0 = time.time()
        try:
            with open(apk, "rb") as f:
                req = urllib.request.Request(url, data=f.read(), method="POST",
                                             headers={**HDR, "Content-Type": "application/octet-stream"})
                res = json.load(urllib.request.urlopen(req, timeout=1800))
            dt = max(time.time() - t0, 0.01)
            print("OK %s  %.1f MB / %.0fs (%.1f MB/s)" % (
                res["name"], os.path.getsize(apk) / 1048576, dt,
                os.path.getsize(apk) / 1048576 / dt), flush=True)
            rel = find_release(tag)  # digest 上传后过一会儿才可查，重新拉一次
            return "VERIFY " + ("OK" if verify(rel, name, apk) else "FAIL")
        except Exception as e:
            last = e
            print("  ! 第 %d 次上传失败: %s" % (attempt, e), flush=True)
            time.sleep(3 * attempt)
    return "FAILED %s  最后一次: %s" % (name, last)


if __name__ == "__main__":
    argv = sys.argv[1:]
    create = "--create" in argv
    verify_only = "--verify-only" in argv
    vers = [a for a in argv if not a.startswith("--")]
    for v in vers:
        if verify_only:
            tag = "mobile-v" + v
            rel = find_release(tag)
            apk = os.path.join(SRC_DIR, "动动妖妖灵-%s.apk" % v)
            if rel is None:
                print("NO_RELEASE %s" % tag)
            else:
                print("%s -> %s" % (tag, "OK" if verify(rel, "ddyyl-%s.apk" % v, apk) else "FAIL"))
        else:
            print(upload(v, create), flush=True)
