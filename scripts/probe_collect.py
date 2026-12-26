# -*- coding: utf-8 -*-
"""
直连采集候选源探测（1080p+ 初筛）

对 config/candidates_main.json 与 config/candidates_4k.json 中所有
http(s) 直连采集候选执行：
  1. 调 ac=videolist&pg=1 看 API 是否可用、返回多少条、耗时
  2. 取第一部片子的播放地址，找 m3u8
  3. 读取 m3u8 前 256KB，解析 master playlist 的 RESOLUTION / BANDWIDTH
  4. 结果写入 config/verification.json（按 api 为 key），供 build.py 收录判断

说明:
  - 只测“能不能出流 + 标称最高分辨率”，不替代家宽/电视端连续 7 天实测；
  - csp_ 秒播源不在此脚本能力范围内，需实机抽样后在 verification.json 人工标记。

运行: python scripts/probe_collect.py
依赖: requests
"""
import copy
import json
import os
import re
import sys
import time
from urllib.parse import urljoin

import requests

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = os.path.join(BASE, "config")
UA = {"User-Agent": "okhttp/3.15"}
RES_RE = re.compile(r"RESOLUTION=(\d+)x(\d+)")
BW_RE = re.compile(r"BANDWIDTH=(\d+)")
TIMEOUT = 15


def log(msg):
    print("[probe] " + msg, flush=True)


def load_json(name):
    with open(os.path.join(CFG, name), encoding="utf-8") as f:
        return json.load(f)


def api_base(api):
    """去掉上游自带的 ?ac=list 等查询后缀，保留路径。"""
    api = (api or "").strip()
    for marker in ("?ac=list", "&ac=list", "?ac=videolist", "&ac=videolist"):
        if marker in api:
            api = api.split(marker)[0]
            break
    return api


def api_join(base, query):
    return base + ("&" if "?" in base else "?") + query


def get_json(url, timeout=TIMEOUT):
    r = requests.get(url, headers=UA, timeout=timeout)
    r.raise_for_status()
    return r.json()


def extract_m3u8(vod_play_url, limit=3):
    urls = []
    for group in (vod_play_url or "").split("$$$"):
        for ep in group.split("#"):
            if "$" in ep:
                title, url = ep.split("$", 1)
            else:
                title, url = "", ep
            url = url.strip()
            if url.startswith("http") and (".m3u8" in url.lower() or ".mp4" in url.lower()):
                if url not in urls:
                    urls.append(url)
    # m3u8 优先
    urls.sort(key=lambda u: 0 if ".m3u8" in u.lower() else 1)
    return urls[:limit]


def probe_playlist(url):
    """返回 (max_height, bandwidth_kbps, note)"""
    try:
        r = requests.get(url, headers=UA, timeout=TIMEOUT, stream=True)
        chunk = b""
        for part in r.iter_content(65536):
            chunk += part
            if len(chunk) >= 262144:
                break
        r.close()
    except requests.RequestException as e:
        return None, None, "playlist error: %s" % type(e).__name__
    text = chunk.decode("utf-8", "ignore")
    if "#EXTM3U" not in text:
        return None, None, "not m3u8 (HTTP %s)" % getattr(r, "status_code", "?")
    heights, bws = [], []
    for m in re.finditer(r"#EXT-X-STREAM-INF:([^\n]+)", text):
        attrs = m.group(1)
        hm = RES_RE.search(attrs)
        if hm:
            heights.append(int(hm.group(2)))
        bm = BW_RE.search(attrs)
        if bm:
            bws.append(int(bm.group(1)))
    if heights:
        return max(heights), (max(bws) // 1000 if bws else None), "master playlist"
    # 媒体列表没有 RESOLUTION；若出现 EXT-X-STREAM-INF 但 chunk 不完整，仍标记 unknown
    return None, None, "media playlist (no RESOLUTION in master)"


def probe_collect(site):
    api = api_base(site.get("api"))
    rec = {"name": site.get("name"), "key": site.get("key"), "api": api, "kind": "collect",
           "checked_at": time.strftime("%Y-%m-%d %H:%M:%S"), "ok": False, "verified": False,
           "api_ms": None, "count": 0, "vod_id": None, "m3u8_checked": 0,
           "max_height": None, "bandwidth_kbps": None, "note": ""}
    t0 = time.time()
    try:
        j = get_json(api_join(api, "ac=videolist&pg=1"))
    except Exception as e:
        rec["note"] = "API 请求失败: %s" % (str(e)[:120])
        return rec
    rec["api_ms"] = int((time.time() - t0) * 1000)
    if not isinstance(j, dict) or not isinstance(j.get("list"), list) or not j.get("list"):
        rec["note"] = "API 返回无 list（可能路径/参数不兼容）"
        return rec
    rec["ok"] = True
    rec["count"] = len(j["list"])
    first = j["list"][0]
    vid = first.get("vod_id")
    rec["vod_id"] = vid
    play = first.get("vod_play_url") or ""
    if not play and vid is not None:
        try:
            d = get_json(api_join(api, "ac=videolist&ids=%s" % vid))
            if isinstance(d, dict) and d.get("list"):
                play = d["list"][0].get("vod_play_url") or ""
        except Exception as e:
            rec["note"] = "详情请求失败: %s" % (str(e)[:80])
    urls = extract_m3u8(play, limit=3)
    if not urls:
        rec["note"] = "未取到 m3u8/mp4 播放地址"
        return rec
    best_h, best_bw, notes = None, None, []
    for u in urls:
        rec["m3u8_checked"] += 1
        h, bw, note = probe_playlist(u)
        notes.append(note)
        if h is not None and (best_h is None or h > best_h):
            best_h, best_bw = h, bw
        elif best_bw is None and bw is not None:
            best_bw = bw
    rec["max_height"] = best_h
    rec["bandwidth_kbps"] = best_bw
    rec["note"] = "; ".join(sorted(set(notes)))
    if best_h is not None and best_h >= 1080:
        rec["verified"] = True
    return rec


def main():
    ver_path = os.path.join(CFG, "verification.json")
    ver = {}
    if os.path.exists(ver_path):
        with open(ver_path, encoding="utf-8") as f:
            ver = json.load(f)
    for name in ("candidates_main.json", "candidates_4k.json"):
        for c in load_json(name).get("candidates", []):
            site, meta = c.get("site", {}), c.get("meta", {})
            if not str(site.get("api", "")).startswith("http"):
                # csp 候选保留已有的人工验证记录；没有则跳过
                continue
            rec = probe_collect(site)
            rec["source"] = name
            ver[api_base(site.get("api"))] = rec
            log("%-22s ok=%s height=%s bw=%s ms=%s %s" % (
                rec["name"], rec["ok"], rec["max_height"], rec["bandwidth_kbps"], rec["api_ms"], rec["note"][:70]))
    with open(ver_path, "w", encoding="utf-8") as f:
        json.dump(ver, f, ensure_ascii=False, indent=2)
    log("written: %s (%d entries)" % (ver_path, len(ver)))


if __name__ == "__main__":
    main()
