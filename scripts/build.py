# -*- coding: utf-8 -*-
"""
new-box-tv 配置构建脚本

输入:
  config/infra.json            基础设施基线（spider/parses/lives/rules/doh 等）
  config/baseline_sites.json   旧仓库全部 69 个站点
  config/core.json             旧仓库 9 个置顶自用源
  config/candidates_main.json  主列表新增候选
  config/candidates_4k.json    4K 专区候选
  config/verification.json     探测/人工验证结果（可选）
  config/policy.json           输出策略

输出:
  dist/family.json             主配置：首页 + 1080p+ 主列表 + 保留类
  dist/family-4k.json          4K 专区独立配置
  dist/report.md               构建与验证报告

运行: python scripts/build.py
"""
import copy
import json
import os
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = os.path.join(BASE, "config")
DIST = os.path.join(BASE, "dist")


def load(name, default=None):
    p = os.path.join(CFG, name)
    if not os.path.exists(p):
        return default
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def site_sig(site):
    """用于去重的站点签名。"""
    api = (site.get("api") or "").strip()
    return (api, site.get("key"))


def clean_site(site):
    """去掉内部元数据字段，只保留 TVBox 认识的字段。"""
    return {k: v for k, v in site.items() if not str(k).startswith("_")}


def norm_ver_key(site):
    return (site.get("api") or "").strip()


def verification_for(site, meta, ver):
    """返回验证记录；兼容按 api 或 key 查询。"""
    if not isinstance(ver, dict):
        return {}
    for k in (norm_ver_key(site), site.get("key")):
        if k and isinstance(ver.get(k), dict):
            return ver[k]
    return {}


def is_verified(site, meta, ver, min_height=1080):
    rec = verification_for(site, meta, ver)
    if not rec:
        return False, None
    if rec.get("verified") is True:
        return True, rec
    return False, rec


def main():
    infra = load("infra.json", {}).get("infra", {})
    baseline = load("baseline_sites.json", {}).get("sites", [])
    core = load("core.json", {}).get("sites", [])
    main_cands = load("candidates_main.json", {}).get("candidates", [])
    cands_4k = load("candidates_4k.json", {}).get("candidates", [])
    policy = load("policy.json", {})
    ver = load("verification.json", {}) or {}
    min_h = policy.get("verification", {}).get("main_collect_min_height", 1080)

    base_by_key = {s.get("key"): s for s in baseline}
    base_sigs = {site_sig(s) for s in baseline}
    core_by_key = {s.get("key"): s for s in core}

    # ---------- 主配置 ----------
    p_main = policy.get("profiles", {}).get("main", {})
    priority_keys = p_main.get("priority_keys", [])
    used_keys, used_sigs = set(), set()
    main_sites = []

    def add_main(site, allow_dup=False):
        s = clean_site(copy.deepcopy(site))
        sig = site_sig(s)
        if not allow_dup and (s.get("key") in used_keys or sig in used_sigs):
            return False
        main_sites.append(s)
        used_keys.add(s.get("key"))
        used_sigs.add(sig)
        return True

    # 1) 首页与优先组（来自基线）
    for k in priority_keys:
        if k in base_by_key:
            add_main(base_by_key[k])

    # 2) 已验证的主列表新增候选
    added_main, skipped_main = [], []
    if p_main.get("include_verified_main", True):
        for c in main_cands:
            site, meta = c.get("site", {}), c.get("meta", {})
            ok, rec = is_verified(site, meta, ver, min_h)
            if ok:
                if add_main(site):
                    added_main.append((site, meta, rec))
            else:
                skipped_main.append((site, meta, rec))

    # 3) 其余基线站点（全部保留）
    for s in baseline:
        add_main(s)

    # 4) 兜底：确保首页在第一位
    home_key = p_main.get("homepage_key")
    if home_key and main_sites and main_sites[0].get("key") != home_key:
        idx = next((i for i, s in enumerate(main_sites) if s.get("key") == home_key), None)
        if idx is not None:
            main_sites.insert(0, main_sites.pop(idx))

    family = {}
    for k, v in infra.items():
        family[k] = copy.deepcopy(v)
    family["sites"] = main_sites

    # ---------- 4K 专区配置 ----------
    p_4k = policy.get("profiles", {}).get("4k", {})
    sites_4k, used4 = [], set()

    def add4(site, prefix=None):
        s = clean_site(copy.deepcopy(site))
        sig = site_sig(s)
        if s.get("key") in used4 or sig in used4:
            return False
        if prefix and not str(s.get("name", "")).startswith(prefix):
            s["name"] = prefix + str(s.get("name", ""))
        sites_4k.append(s)
        used4.add(s.get("key"))
        used4.add(sig)
        return True

    if p_4k.get("include_baseline_4k", True):
        for s in baseline:
            nm = str(s.get("name", ""))
            if "4K" in nm.upper() or s.get("key") in ("双星", "即刻", "移动"):
                add4(s)

    # 已验证的 4K 直连候选（星光4K 等）同时进入 4K 专区
    for c in main_cands:
        site, meta = c.get("site", {}), c.get("meta", {})
        if meta.get("also_4k"):
            ok, rec = is_verified(site, meta, ver, min_h)
            if ok:
                add4(site)

    # 4K 秒播候选：4K 专区是试验田，候选默认全部放入并标注“待验证”
    if p_4k.get("include_4k_candidates", True):
        for c in cands_4k:
            site = c.get("site", {})
            add4(site)

    # 兜底源：放在 4K 专区最后
    fb = p_4k.get("fallback_key") or p_main.get("fallback_key") or "lzzy"
    if fb in core_by_key:
        add4(core_by_key[fb])
    elif fb in base_by_key:
        add4(base_by_key[fb])

    family_4k = {}
    for k, v in infra.items():
        family_4k[k] = copy.deepcopy(v)
    family_4k["sites"] = sites_4k

    # ---------- 写出 ----------
    os.makedirs(DIST, exist_ok=True)
    with open(os.path.join(DIST, "family.json"), "w", encoding="utf-8") as f:
        json.dump(family, f, ensure_ascii=False, indent=2)
    with open(os.path.join(DIST, "family-4k.json"), "w", encoding="utf-8") as f:
        json.dump(family_4k, f, ensure_ascii=False, indent=2)

    # ---------- 报告 ----------
    now = time.strftime("%Y-%m-%d %H:%M:%S")
    lines = ["# new-box-tv 构建报告", "", f"- 生成时间: {now}", f"- 主配置站点数: {len(main_sites)}（基线 {len(baseline)} + 已验证新增 {len(added_main)}）",
             f"- 4K 专区站点数: {len(sites_4k)}", f"- 首页: {main_sites[0].get('name') if main_sites else '-'}；兜底: {fb}", ""]

    lines += ["## 主列表新增候选状态", "", "| 站点 | 类型 | 状态 | 成功率 | 真实高度(中位/最佳) | 码率kbps | 延迟ms | 说明 |", "|---|---|---|---|---|---|---|---|"]
    for site, meta, rec in added_main + skipped_main:
        rec = rec or {}
        if rec.get("verified") is True:
            status = "已收录"
        elif meta.get("kind") == "collect" and rec.get("rounds_total"):
            okn, total = rec.get("ok_rounds", 0), rec.get("rounds_total", 0)
            need = max(1, -(-total * 3 // 5))  # ceil(0.6 * total)
            if okn == 0:
                status = "本轮不可达"
            elif okn < need:
                status = "稳定性不足"
            elif rec.get("actual_height_median") is not None and (rec.get("actual_height_median", 0) < 1080 or (rec.get("actual_width_median") or 0) < 1920):
                status = "清晰度不足(中位)"
            else:
                status = "未达稳定1080p"
        else:
            status = rec.get("status") or meta.get("status") or "待验证"
        heights = "%sx%s / %sx%s" % (
            rec.get("actual_width_median") or "-", rec.get("actual_height_median") or "-",
            rec.get("actual_width") or "-", rec.get("actual_height") or "-")
        rate = "%s/%s" % (rec.get("ok_rounds", "-"), rec.get("rounds_total", "-")) if meta.get("kind") == "collect" else "-"
        bw = rec.get("actual_bitrate_kbps") or rec.get("declared_bandwidth_kbps") or "-"
        lines.append("| {} | {} | {} | {} | {} | {} | {} | {} |".format(
            site.get("name"), meta.get("kind"), status, rate, heights, bw, rec.get("api_ms", "-"),
            (rec.get("note") or meta.get("note") or "")[:180]))

    lines += ["", "## 4K 专区候选（均为待实机验证）", "", "| 站点 | api | 说明 |", "|---|---|---|"]
    for c in cands_4k:
        s = c.get("site", {})
        lines.append("| {} | {} | {} |".format(s.get("name"), s.get("api"), c.get("meta", {}).get("note", "")))

    lines += ["", "## 说明", "",
              "- 主列表只自动收录实测 ≥1080p 的直连采集候选；秒播/爬虫候选需实机验证后在 `config/verification.json` 人工标记 `verified: true`。",
              "- 4K 专区为独立配置 `dist/family-4k.json`，属于试验田；其中秒播候选可能依赖网盘/APP 接口，未必开箱即用。",
              "- 旧仓库的 69 个站点全部保留在主配置中；4K 专区只放 4K 相关站点。"]
    with open(os.path.join(DIST, "report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(f"[build] family.json: {len(main_sites)} sites (baseline {len(baseline)} + verified {len(added_main)})")
    print(f"[build] family-4k.json: {len(sites_4k)} sites")
    print(f"[build] report: {os.path.join(DIST, 'report.md')}")


if __name__ == "__main__":
    main()
