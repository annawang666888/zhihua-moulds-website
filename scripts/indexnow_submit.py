#!/usr/bin/env python3
"""
IndexNow 主动推送脚本（Bing / Yandex 共享协议）
用法：
  python3 scripts/indexnow_submit.py            # 干跑，只打印将要提交的 URL
  python3 scripts/indexnow_submit.py --go       # 正式推送全站 sitemap URL
  python3 scripts/indexnow_submit.py --go URL1 URL2 ...  # 只推送指定 URL

前置条件：根目录 {KEY}.txt 已随部署上线（Bing 会回抓 keyLocation 验证归属）。
部署后跑一次 --go 做首次全量提交；以后日常更新可只传单篇 URL。
仅用标准库，零依赖。2026-12-01 建。
"""
import json
import re
import sys
import urllib.request
from pathlib import Path

HOST = "zhihuamoulds.com"
KEY = "a29fa2e195ac48f4b6450cfb9fb12514"
KEY_LOCATION = f"https://{HOST}/{KEY}.txt"
ENDPOINTS = [
    "https://api.indexnow.org/indexnow",   # 官方聚合入口
    "https://www.bing.com/indexnow",       # Bing 直连兜底
]
REPO_ROOT = Path(__file__).resolve().parent.parent
SITEMAP = REPO_ROOT / "sitemap.xml"


def load_urls():
    xml = SITEMAP.read_text(encoding="utf-8")
    urls = re.findall(r"<loc>([^<]+)</loc>", xml)
    # 去重保序，只保留本站 https URL
    seen, out = set(), []
    for u in urls:
        if u.startswith(f"https://{HOST}/") and u not in seen:
            seen.add(u)
            out.append(u)
    return out


def submit(url_list):
    if len(url_list) > 10000:
        sys.exit("IndexNow 单次上限 10,000 URL，请分批")
    payload = {
        "host": HOST,
        "key": KEY,
        "keyLocation": KEY_LOCATION,
        "urlList": url_list,
    }
    data = json.dumps(payload).encode("utf-8")
    last_err = None
    for ep in ENDPOINTS:
        req = urllib.request.Request(
            ep, data=data, headers={"Content-Type": "application/json; charset=utf-8"}
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                code = resp.status
            # 200=已接受 202=校验中，都算成功
            print(f"[OK] {ep} -> HTTP {code}，提交 {len(url_list)} 个 URL")
            if code in (200, 202):
                return True
        except Exception as e:  # noqa: BLE001
            last_err = f"{ep} 失败: {e}"
            print(f"[WARN] {last_err}")
    print(f"[FAIL] 所有入口均失败：{last_err}")
    return False


def main():
    args = sys.argv[1:]
    do_go = "--go" in args
    extras = [a for a in args if a != "--go"]

    urls = extras if extras else load_urls()
    print(f"Host: {HOST}")
    print(f"Key 文件: {KEY_LOCATION}")
    print(f"URL 数量: {len(urls)}")
    for u in urls[:5]:
        print(f"  {u}")
    if len(urls) > 5:
        print(f"  ... 其余 {len(urls)-5} 个")

    if not do_go:
        print("\n干跑结束。确认无误后加 --go 正式推送。")
        return
    ok = submit(urls)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
