# -*- coding: utf-8 -*-
"""
直连采集候选源探测（可用性 / 稳定性 / 清晰度）

对 config/candidates_main.json 与 config/candidates_4k.json 中所有 http(s) 直连候选：
  1. 多轮探测 API 可用性、延迟、返回条数
  2. 取第一部片子的播放地址，解析 m3u8（master playlist 的 RESOLUTION/BANDWIDTH）
  3. 下载首个媒体分片，用 PyAV 读取真实视频流宽高/编码/码率
  4. 汇总多轮成功率、真实高度、稳定性，写入 config/verification.json

说明:
  - 只测“API 能出流 + 真实分片分辨率”，不等同于电视端连续 7 天观看体验；
  - 当前开发机所在网络对部分国内站可能超时/重置，失败不等于源已死，需国内节点复测；
  - csp_ 秒播/网盘源不在此脚本能力范围内，需蜂蜜实机抽样。

运行:
  python scripts/probe_collect.py --rounds 3 --interval 15 --workers 10 --timeout 8
依赖: requests, av (PyAV)
"""
import argparse
import io
import json
import math
import os
import re
import statistics
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urljoin

import requests

try:
    import av
    av.logging.set_level(av.logging.PANIC)
    HAS_AV = True
except Exception:
    HAS_AV = False

try:
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    HAS_CRYPTO = True
except Exception:
    HAS_CRYPTO = False

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = os.path.join(BASE, "config")
UA = {"User-Agent": "okhttp/3.15"}
RES_RE = re.compile(r"RESOLUTION=(\d+)x(\d+)")
BW_RE = re.compile(r"BANDWIDTH=(\d+)")
DEFAULT_TIMEOUT = 8


def log(msg):
    print("[probe] " + msg, flush=True)


def load_json(name):
    with open(os.path.join(CFG, name), encoding="utf-8") as f:
        return json.load(f)


def api_base(api):
    api = (api or "").strip()
    for marker in ("?ac=list", "&ac=list", "?ac=videolist", "&ac=videolist"):
        if marker in api:
            api = api.split(marker)[0]
            break
    return api


def api_join(base, query):
    return base + ("&" if "?" in base else "?") + query


def get_json(url, timeout):
    r = requests.get(url, headers=UA, timeout=timeout)
    r.raise_for_status()
    return r.json()


def fetch_text(url, timeout, max_bytes=1048576):
    r = requests.get(url, headers=UA, timeout=timeout, stream=True)
    try:
        if r.status_code not in (200, 206):
            return None, "HTTP %s" % r.status_code
        buf = b""
        for part in r.iter_content(32768):
            buf += part
            if len(buf) >= max_bytes:
                break
        return buf.decode("utf-8", "ignore"), None
    finally:
        r.close()


def extract_m3u8(vod_play_url, limit=2):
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
    urls.sort(key=lambda u: 0 if ".m3u8" in u.lower() else 1)
    return urls[:limit]


CATEGORY_PRIORITY = ["电影", "动作片", "剧情片", "科幻片", "喜剧片", "爱情片", "战争片", "犯罪片", "悬疑片",
                     "国产剧", "电视剧", "连续剧", "港剧", "欧美剧", "动漫"]


def pick_sample(api, first, timeout):
    """优先从“电影/剧集”分类取样，避免首页最新全是竖屏短剧导致误判。"""
    try:
        lst = get_json(api_join(api, "ac=list"), timeout)
        classes = lst.get("class") if isinstance(lst, dict) else None
        if not isinstance(classes, list) or not classes:
            return first, "最新", first.get("vod_name")
        norm = []
        for c in classes:
            if isinstance(c, dict):
                norm.append((str(c.get("type_id", c.get("type", ""))), str(c.get("type_name", c.get("name", "")))))
            elif isinstance(c, str):
                norm.append((c, c))
        for kw in CATEGORY_PRIORITY:
            for tid, tname in norm:
                if kw in tname and tid:
                    try:
                        j = get_json(api_join(api, "ac=videolist&pg=1&t=%s" % tid), timeout)
                        items = j.get("list") if isinstance(j, dict) else None
                        if isinstance(items, list) and items:
                            return items[0], tname, items[0].get("vod_name")
                    except Exception:
                        continue
    except Exception:
        pass
    return first, "最新", first.get("vod_name")


def parse_master(text, base_url):
    variants = []
    lines = [l.strip() for l in text.splitlines()]
    for i, line in enumerate(lines):
        if not line.startswith("#EXT-X-STREAM-INF:"):
            continue
        attrs = line[len("#EXT-X-STREAM-INF:"):]
        hm = RES_RE.search(attrs)
        bm = BW_RE.search(attrs)
        uri = None
        for nxt in lines[i + 1:]:
            if not nxt:
                continue
            if nxt.startswith("#"):
                break
            uri = nxt
            break
        if uri:
            variants.append({
                "url": urljoin(base_url, uri),
                "height": int(hm.group(2)) if hm else None,
                "width": int(hm.group(1)) if hm else None,
                "bandwidth_kbps": int(bm.group(1)) // 1000 if bm else None,
            })
    return variants


def parse_media(text, base_url):
    segments, encryption, init_url = [], None, None
    media_sequence = 0
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#EXT-X-MEDIA-SEQUENCE:"):
            try:
                media_sequence = int(line.split(":", 1)[1].strip())
            except Exception:
                media_sequence = 0
            continue
        if line.startswith("#EXT-X-KEY"):
            attrs = line.split(":", 1)[1] if ":" in line else ""
            if "METHOD=NONE" in attrs:
                encryption = None
                continue
            method = None
            uri = None
            iv = None
            for m in re.finditer(r'([A-Z0-9-]+)=("[^"]*"|[^,]*)', attrs):
                k, v = m.group(1), m.group(2).strip('"')
                if k == "METHOD":
                    method = v
                elif k == "URI":
                    uri = urljoin(base_url, v)
                elif k == "IV":
                    iv = v
            if method and method != "NONE":
                encryption = {"method": method, "uri": uri, "iv": iv, "media_sequence": media_sequence}
            continue
        if line.startswith("#EXT-X-MAP"):
            m = re.search(r'URI="([^"]+)"', line)
            if m:
                init_url = urljoin(base_url, m.group(1))
            continue
        if line.startswith("#"):
            continue
        segments.append(urljoin(base_url, line))
    return segments, encryption, init_url


def fetch_bytes(url, timeout, max_bytes=12 * 1024 * 1024):
    r = requests.get(url, headers=UA, timeout=timeout, stream=True)
    try:
        if r.status_code not in (200, 206):
            return None, "HTTP %s" % r.status_code
        buf = b""
        for part in r.iter_content(65536):
            buf += part
            if len(buf) >= max_bytes:
                break
        return buf, None
    finally:
        r.close()


def probe_segment_data(data, timeout, init_url=None):
    if init_url:
        init, ierr = fetch_bytes(init_url, timeout)
        if init and not ierr:
            data = init + data
    if not HAS_AV:
        return {"note": "PyAV unavailable; segment %d bytes fetched" % len(data)}
    try:
        with av.open(io.BytesIO(data)) as container:
            vstreams = list(container.streams.video)
            if not vstreams:
                return {"note": "segment has no video stream (%d bytes)" % len(data)}
            v = vstreams[0]
            ctx = v.codec_context
            width, height = ctx.width, ctx.height
            dur = None
            try:
                if v.duration is not None and v.time_base is not None:
                    dur = float(v.duration * v.time_base)
            except Exception:
                dur = None
            bitrate = None
            try:
                br = ctx.bit_rate
                if br:
                    bitrate = int(br) // 1000
            except Exception:
                bitrate = None
            if bitrate is None and dur and dur > 0:
                bitrate = int(len(data) * 8 / dur / 1000)
            return {
                "actual_width": width,
                "actual_height": height,
                "actual_codec": ctx.name,
                "actual_bitrate_kbps": bitrate,
                "segment_bytes": len(data),
                "note": "segment ok",
            }
    except Exception as e:
        return {"note": "PyAV error: %s" % str(e)[:80]}


def probe_segment(seg_url, timeout, init_url=None):
    data, err = fetch_bytes(seg_url, timeout)
    if err or not data:
        return {"note": "segment fetch: %s" % (err or "empty")}
    return probe_segment_data(data, timeout, init_url)


def decrypt_aes128(data, key, iv):
    dec = Cipher(algorithms.AES(key), modes.CBC(iv)).decryptor()
    out = dec.update(data) + dec.finalize()
    pad = out[-1] if out else 0
    if 0 < pad <= 16 and out.endswith(bytes([pad]) * pad):
        out = out[:-pad]
    return out


def probe_m3u8(url, timeout):
    out = {"declared_height": None, "declared_bandwidth_kbps": None,
           "actual_width": None, "actual_height": None, "actual_codec": None,
           "actual_bitrate_kbps": None, "segment_bytes": None, "note": ""}
    text, err = fetch_text(url, timeout)
    if err or not text:
        out["note"] = "playlist: %s" % (err or "empty")
        return out
    if "#EXTM3U" not in text:
        out["note"] = "not m3u8"
        return out
    media_text, media_url = text, url
    notes = []
    if "#EXT-X-STREAM-INF:" in text:
        variants = parse_master(text, url)
        if variants:
            best = max(variants, key=lambda v: ((v.get("height") or 0), (v.get("bandwidth_kbps") or 0)))
            out["declared_height"] = best.get("height")
            out["declared_bandwidth_kbps"] = best.get("bandwidth_kbps")
            notes.append("master best=%sp/%skbps" % (best.get("height"), best.get("bandwidth_kbps")))
            media_url = best["url"]
            media_text, err = fetch_text(media_url, timeout)
            if err or not media_text:
                notes.append("variant playlist: %s" % (err or "empty"))
                out["note"] = "; ".join(notes)
                return out
    elif ".mp4" in url.lower():
        out["note"] = "mp4 direct (segment probe skipped)"
        return out
    else:
        notes.append("media playlist (no master RESOLUTION)")
    segments, encryption, init_url = parse_media(media_text, media_url)
    if encryption:
        if encryption.get("method") == "AES-128" and HAS_CRYPTO and encryption.get("uri") and segments:
            key, kerr = fetch_bytes(encryption["uri"], timeout, max_bytes=64)
            if kerr or not key or len(key) != 16:
                notes.append("AES key fetch failed; actual resolution skipped")
            else:
                iv_hex = encryption.get("iv")
                if iv_hex:
                    iv = bytes.fromhex(iv_hex[2:] if iv_hex.lower().startswith("0x") else iv_hex)
                    iv = iv.rjust(16, b"\0")[:16]
                else:
                    iv = int(encryption.get("media_sequence") or 0).to_bytes(16, "big")
                seg_data, serr = fetch_bytes(segments[0], timeout)
                if serr or not seg_data:
                    notes.append("encrypted segment fetch: %s" % (serr or "empty"))
                else:
                    try:
                        plain = decrypt_aes128(seg_data, key, iv)
                        seg = probe_segment_data(plain, timeout, init_url)
                        for k in ("actual_width", "actual_height", "actual_codec", "actual_bitrate_kbps", "segment_bytes"):
                            out[k] = seg.get(k)
                        notes.append("AES-128 decrypted; " + seg.get("note", ""))
                    except Exception as e:
                        notes.append("AES decrypt error: %s" % str(e)[:60])
        else:
            notes.append("segment encrypted (%s); actual resolution skipped" % (encryption.get("method") or "?"))
    elif not segments:
        notes.append("no media segments")
    elif not HAS_AV:
        notes.append("PyAV unavailable")
    else:
        seg = probe_segment(segments[0], timeout, init_url)
        for k in ("actual_width", "actual_height", "actual_codec", "actual_bitrate_kbps", "segment_bytes"):
            out[k] = seg.get(k)
        notes.append(seg.get("note", ""))
    out["note"] = "; ".join([n for n in notes if n])
    return out


def probe_collect(site, timeout=DEFAULT_TIMEOUT):
    api = api_base(site.get("api"))
    rec = {"name": site.get("name"), "key": site.get("key"), "api": api, "checked_at": time.strftime("%Y-%m-%d %H:%M:%S"),
           "ok": False, "api_ms": None, "count": 0, "vod_id": None, "m3u8_checked": 0,
           "sample_title": None, "sample_category": None,
           "declared_height": None, "declared_bandwidth_kbps": None,
           "actual_width": None, "actual_height": None, "actual_codec": None, "actual_bitrate_kbps": None,
           "segment_bytes": None, "note": ""}
    t0 = time.time()
    try:
        j = get_json(api_join(api, "ac=videolist&pg=1"), timeout)
    except Exception as e:
        rec["note"] = "API 请求失败: %s" % (str(e)[:120])
        return rec
    rec["api_ms"] = int((time.time() - t0) * 1000)
    if not isinstance(j, dict) or not isinstance(j.get("list"), list) or not j.get("list"):
        rec["note"] = "API 返回无 list（可能路径/参数不兼容或返回 XML）"
        return rec
    rec["ok"] = True
    rec["count"] = len(j["list"])
    first = j["list"][0]
    chosen, sample_cat, sample_title = pick_sample(api, first, timeout)
    rec["sample_category"] = sample_cat
    rec["sample_title"] = sample_title
    vid = chosen.get("vod_id")
    rec["vod_id"] = vid
    play = chosen.get("vod_play_url") or ""
    if not play and vid is not None:
        try:
            d = get_json(api_join(api, "ac=videolist&ids=%s" % vid), timeout)
            if isinstance(d, dict) and d.get("list"):
                play = d["list"][0].get("vod_play_url") or ""
        except Exception as e:
            rec["note"] = "详情请求失败: %s" % (str(e)[:80])
    urls = extract_m3u8(play, limit=2)
    if not urls:
        rec["note"] = "未取到 m3u8/mp4 播放地址"
        return rec
    results, notes = [], []
    for u in urls:
        rec["m3u8_checked"] += 1
        r = probe_m3u8(u, timeout)
        results.append(r)
        notes.append(r.get("note", ""))
    best = max(results, key=lambda r: ((r.get("actual_height") or 0), (r.get("declared_height") or 0), (r.get("actual_bitrate_kbps") or 0), (r.get("declared_bandwidth_kbps") or 0)))
    for k in ("declared_height", "declared_bandwidth_kbps", "actual_width", "actual_height", "actual_codec", "actual_bitrate_kbps", "segment_bytes"):
        rec[k] = best.get(k)
    rec["note"] = "; ".join([n for n in notes if n])
    return rec


def aggregate(site, runs, total_rounds):
    ok_runs = [r for r in runs if r.get("ok")]
    ok_rounds = len(ok_runs)
    actuals = [r["actual_height"] for r in runs if isinstance(r.get("actual_height"), (int, float))]
    decls = [r["declared_height"] for r in runs if isinstance(r.get("declared_height"), (int, float))]
    actual_height = max(actuals) if actuals else None
    declared_height = max(decls) if decls else None
    actual_bws = [r["actual_bitrate_kbps"] for r in runs if isinstance(r.get("actual_bitrate_kbps"), (int, float))]
    decl_bws = [r["declared_bandwidth_kbps"] for r in runs if isinstance(r.get("declared_bandwidth_kbps"), (int, float))]
    api_ms_ok = [r["api_ms"] for r in ok_runs if isinstance(r.get("api_ms"), (int, float))]
    threshold = max(1, math.ceil(total_rounds * 0.6))
    if ok_rounds == total_rounds:
        stability = "good"
    elif ok_rounds >= threshold:
        stability = "fair"
    else:
        stability = "poor"
    actual_widths = [r["actual_width"] for r in runs if isinstance(r.get("actual_width"), (int, float))]
    actual_width = max(actual_widths) if actual_widths else None
    median_height = int(statistics.median(actuals)) if actuals else None
    median_width = int(statistics.median(actual_widths)) if actual_widths else None
    # 稳定高清判定：多轮成功率达到门槛，且“成功轮次的真实分辨率中位数”达到 1920x1080；
    # 避免某一轮偶发 1080p、其余轮次只有 800p 的源被误判为稳定 1080p。
    verified = bool(ok_rounds >= threshold and len(actuals) >= threshold and len(actual_widths) >= threshold
                    and median_height is not None and median_width is not None
                    and median_height >= 1080 and median_width >= 1920)
    notes = []
    for r in runs:
        if not r.get("ok"):
            notes.append(r.get("note") or "API 失败")
        elif r.get("note"):
            notes.append(r.get("note"))
    # 去重保序
    uniq = []
    for n in notes:
        if n and n not in uniq:
            uniq.append(n)
    rec = {
        "name": site.get("name"), "key": site.get("key"), "api": api_base(site.get("api")), "kind": "collect",
        "checked_at": runs[-1].get("checked_at") if runs else time.strftime("%Y-%m-%d %H:%M:%S"),
        "ok": ok_rounds > 0,
        "ok_rounds": ok_rounds, "rounds_total": total_rounds, "success_rate": round(ok_rounds / float(total_rounds), 2),
        "stability": stability,
        "api_ms": int(sum(api_ms_ok) / len(api_ms_ok)) if api_ms_ok else None,
        "count": max([r.get("count") or 0 for r in runs] or [0]),
        "vod_id": next((r.get("vod_id") for r in runs if r.get("vod_id") is not None), None),
        "sample_title": next((r.get("sample_title") for r in runs if r.get("sample_title")), None),
        "sample_category": next((r.get("sample_category") for r in runs if r.get("sample_category")), None),
        "m3u8_checked": max([r.get("m3u8_checked") or 0 for r in runs] or [0]),
        "declared_height": declared_height,
        "declared_bandwidth_kbps": max(decl_bws) if decl_bws else None,
        "actual_height": actual_height,
        "actual_height_best": actual_height,
        "actual_height_median": median_height,
        "actual_width": actual_width,
        "actual_width_median": median_width,
        "actual_codec": next((r.get("actual_codec") for r in runs if r.get("actual_codec")), None),
        "actual_bitrate_kbps": max(actual_bws) if actual_bws else None,
        "segment_bytes": max([r["segment_bytes"] for r in runs if isinstance(r.get("segment_bytes"), (int, float))] or [None]) if any(isinstance(r.get("segment_bytes"), (int, float)) for r in runs) else None,
        "max_height": actual_height if actual_height is not None else declared_height,
        "height_source": "actual" if actual_height is not None else ("declared" if declared_height is not None else None),
        "verified": verified,
        "note": " | ".join(uniq)[:600],
        "runs": runs,
    }
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--interval", type=int, default=15)
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT)
    ap.add_argument("--only", default="")
    args = ap.parse_args()

    ver_path = os.path.join(CFG, "verification.json")
    ver = {}
    if os.path.exists(ver_path):
        with open(ver_path, encoding="utf-8") as f:
            ver = json.load(f)
    # 保留非直连（csp 人工）记录
    for k in list(ver.keys()):
        if isinstance(ver[k], dict) and ver[k].get("kind") != "collect":
            pass
        else:
            ver.pop(k, None)

    sites = []
    seen = set()
    for name in ("candidates_main.json", "candidates_4k.json"):
        for c in load_json(name).get("candidates", []):
            site = c.get("site", {})
            if not str(site.get("api", "")).startswith("http"):
                continue
            if args.only and args.only not in str(site.get("name", "")) and args.only not in str(site.get("key", "")):
                continue
            sig = api_base(site.get("api"))
            if sig in seen:
                continue
            seen.add(sig)
            sites.append(site)

    log("direct candidates: %d | rounds=%d interval=%ds workers=%d timeout=%ds deep=%s" % (
        len(sites), args.rounds, args.interval, args.workers, args.timeout, HAS_AV))
    history = {api_base(s.get("api")): [] for s in sites}
    for rnd in range(1, args.rounds + 1):
        t0 = time.time()
        ok_n = 0
        with ThreadPoolExecutor(max_workers=args.workers) as ex:
            futs = {ex.submit(probe_collect, s, args.timeout): s for s in sites}
            for fut in as_completed(futs):
                s = futs[fut]
                try:
                    rec = fut.result()
                except Exception as e:
                    rec = {"ok": False, "note": "probe exception: %r" % (e,), "checked_at": time.strftime("%Y-%m-%d %H:%M:%S")}
                history[api_base(s.get("api"))].append(rec)
                if rec.get("ok"):
                    ok_n += 1
        log("round %d/%d done in %.1fs: API ok %d/%d" % (rnd, args.rounds, time.time() - t0, ok_n, len(sites)))
        # 每轮落盘，避免中途丢失
        for s in sites:
            k = api_base(s.get("api"))
            if history[k]:
                ver[k] = aggregate(s, history[k], len(history[k]))
        with open(ver_path, "w", encoding="utf-8") as f:
            json.dump(ver, f, ensure_ascii=False, indent=2)
        if rnd < args.rounds:
            time.sleep(args.interval)

    # 最终按完整轮数重算
    for s in sites:
        k = api_base(s.get("api"))
        ver[k] = aggregate(s, history[k], args.rounds)
    with open(ver_path, "w", encoding="utf-8") as f:
        json.dump(ver, f, ensure_ascii=False, indent=2)

    log("---- summary ----")
    for s in sites:
        k = api_base(s.get("api"))
        r = ver[k]
        log("%-22s ok=%s/%s stability=%-4s actual=%s declared=%s verified=%s %s" % (
            str(r.get("name"))[:22], r.get("ok_rounds"), r.get("rounds_total"), r.get("stability"),
            r.get("actual_height"), r.get("declared_height"), r.get("verified"), (r.get("note") or "")[:60]))
    log("written: %s (%d entries)" % (ver_path, len(ver)))


if __name__ == "__main__":
    main()
