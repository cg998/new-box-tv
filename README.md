# new-box-b

家庭影视源整合配置仓库（TvBox / FongMi 生态），目标：

- **主列表**：稳定 `1080p+`，沿用旧仓库全部可用站点并逐步加入实测通过的高清源；
- **4K 专区**：独立配置，集中放 4K/高码率候选，不污染主列表和父母端默认体验；
- **旧仓库不变**：[cg998/TvBox](https://github.com/cg998/TvBox) 继续给父母使用，本仓库独立演进。

> 当前状态：v0.1 配置骨架。已迁移旧仓库 69 个站点与全部基础设施字段，新增 11 个主列表候选、14 个 4K 候选；候选尚未全部实测，详见 `dist/report.md`。

## 输出

| 文件 | 用途 |
|---|---|
| `dist/family.json` | 主配置：首页 + 1080p+ 主列表 + 旧仓库全部保留类 |
| `dist/family-4k.json` | 4K 专区独立配置（试验田，候选需实机验证） |
| `dist/report.md` | 本次构建与候选验证状态 |

当前主配置共 **69** 个站点（旧仓库基线全部保留，已验证新增 0 个）；4K 专区共 **18** 个站点（3 个基线 4K 站 + 14 个 4K 秒播候选 + 量子兜底）。

## 目录

```text
config/
  infra.json             基础设施基线（spider/parses/lives/rules/doh 等，取自旧仓库）
  baseline_sites.json    旧仓库 69 个站点全量基线
  core.json              旧仓库 9 个置顶自用源
  candidates_main.json   主列表新增候选（8 个直连采集 + 3 个 csp）
  candidates_4k.json     4K 专区候选（14 个 csp 秒播类）
  verification.json      探测/人工验证结果（按 api 索引）
  policy.json            首页、优先级、收录规则
scripts/
  probe_collect.py       直连候选探测：API 可用性 + m3u8 RESOLUTION/BANDWIDTH
  build.py               生成 dist/family.json、dist/family-4k.json、dist/report.md
dist/
  family.json
  family-4k.json
  report.md
```

## 收录规则

- **直连采集候选**（`type: 1` 的 http API）：`probe_collect.py` 实测 API 可用且 master playlist 标称最大高度 `>= 1080` 才自动进入主列表。
- **秒播/爬虫候选**（`csp_`）：脚本无法判定真实清晰度和可播性，必须在实机上抽样确认后，在 `config/verification.json` 中对应条目写入 `"verified": true` 才会进入主列表。
- **4K 专区**：独立配置，候选默认全部放入并标注“待实机验证”；后续按实机结果逐批转正或剔除。
- **首页**：当前保持 `独播 • 影视`（分类最全，照顾父母浏览习惯）；某个稳定高清源连续观察 7 天满足“实测 ≥1080p + 分类齐全 + 延迟可接受 + 无登录”后，再修改 `config/policy.json` 的 `homepage_key`。
- **保留类**：短剧、体育、儿童、戏曲、养生、APP 逆向源、盘搜等旧站点全部保留，不删减。

## 运行

```powershell
python scripts/probe_collect.py   # 可选：重测直连候选，更新 config/verification.json
python scripts/build.py           # 生成 dist/family.json、dist/family-4k.json、dist/report.md
```

依赖：Python 3.9+、`requests`。

## 2026-12-26 首轮探测结论

从当前开发机网络探测 8 个直连候选：

- API 可用：天涯、尤酷、建安、巨量、无尽（其中尤酷 master playlist 仅标称 536p、无尽标称 720p，均未达到 1080p）；
- 天涯、巨量为 media playlist（无 `RESOLUTION`），无法仅凭 master playlist 判定，需要后续用 ffprobe 抽查真实分片；
- 星光 4K 直连、暴风、最大 API 超时（当前网络原因或接口不可用，待国内节点复测）；
- 结论：**首轮没有新增直连候选达到自动收录门槛**，主列表暂保持旧仓库 69 站不变。

4K 秒播候选（玩偶、快映、木偶、闪电、虎斑、花卷、种子、七味、搬运、指南、茉莉、泡沫、爱盼、卡卡）全部待实机验证。

## 壳子路线说明

- 本仓库只负责站点配置，不包含 APK 源码。
- 实测手机上的 `NewBox 2.0.5`（`com.truthvision.homecare.nb.bn`）是 TVBox 系商业修改版：含 360 加固、多个广告 SDK（穿山甲/广点通/快手/百度/倍孜/Octopus 等）与较多敏感权限，无公开源码，**不作为二创底座**，仅可作为加载配置的测试客户端。
- 后续壳子建议以可编译的开源底座为主（FongMi/TV 系或可编译的 TVBoxOS/Box 分支），先做换名/图标/默认配置/简约首页，再评估自动换源等深度功能。
