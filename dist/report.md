# new-box-b 构建报告

- 生成时间: 2026-12-26 21:43:56
- 主配置站点数: 69（基线 69 + 已验证新增 0）
- 4K 专区站点数: 18
- 首页: 独播 • 影视；兜底: lzzy

## 主列表新增候选状态

| 站点 | 类型 | 状态 | 最大高度 | 码率kbps | 延迟ms | 说明 |
|---|---|---|---|---|---|---|
| 影视 • 星光4K[直连] | collect | candidate | None | None | None | API 请求失败: HTTPSConnectionPool(host='xkykmovie.com', port=443): Read timed out. (read timeout=15) |
| 影视 • 天涯 | collect | candidate | None | None | 4673 | media playlist (no RESOLUTION in master) |
| 影视 • 尤酷[直连] | collect | candidate | 536 | 2000 | 10014 | master playlist |
| 影视 • 建安 | collect | candidate | None | None | 538 | 未取到 m3u8/mp4 播放地址 |
| 影视 • 暴風[直连] | collect | candidate | None | None | None | API 请求失败: HTTPSConnectionPool(host='apibfzy.com', port=443): Read timed out. (read timeout=15) |
| 影视 • 巨量 | collect | candidate | None | None | 1965 | media playlist (no RESOLUTION in master) |
| 影视 • 无尽 | collect | candidate | 720 | 0 | 7660 | master playlist |
| 影视 • 最大 | collect | candidate | None | None | None | API 请求失败: HTTPSConnectionPool(host='api.zuidapi.com', port=443): Read timed out. |
| 金牌 • 影视 | csp | candidate_manual | - | - | - | 秒播/爬虫源，脚本无法判定清晰度，需实机抽样后人工确认 |
| 看剧 • 影视 | csp | candidate_manual | - | - | - | 秒播/爬虫源，脚本无法判定清晰度，需实机抽样后人工确认 |
| 星辰 • 影视 | csp | candidate_manual | - | - | - | 秒播/爬虫源，脚本无法判定清晰度，需实机抽样后人工确认 |

## 4K 专区候选（均为待实机验证）

| 站点 | api | 说明 |
|---|---|---|
| 玩偶 • 4K | csp_Wogg | 4K 专区候选；部分依赖网盘分享/APP 接口，可能需登录或 cookie，待实机验证 |
| 快映 • 4K | csp_PanWebShare | 4K 专区候选；部分依赖网盘分享/APP 接口，可能需登录或 cookie，待实机验证 |
| 木偶 • 4K | csp_PanWebShare | 4K 专区候选；部分依赖网盘分享/APP 接口，可能需登录或 cookie，待实机验证 |
| 闪电 • 4K | csp_PanWebShare | 4K 专区候选；部分依赖网盘分享/APP 接口，可能需登录或 cookie，待实机验证 |
| 虎斑 • 4K | csp_PanWebShare | 4K 专区候选；部分依赖网盘分享/APP 接口，可能需登录或 cookie，待实机验证 |
| 花卷 • 4K | csp_PanWebShareHJ | 4K 专区候选；部分依赖网盘分享/APP 接口，可能需登录或 cookie，待实机验证 |
| 种子 • 4K | csp_SeedHub | 4K 专区候选；部分依赖网盘分享/APP 接口，可能需登录或 cookie，待实机验证 |
| 七味 • 4K | csp_Qiwei | 4K 专区候选；部分依赖网盘分享/APP 接口，可能需登录或 cookie，待实机验证 |
| 搬运 • 4K | csp_BanYunDao | 4K 专区候选；部分依赖网盘分享/APP 接口，可能需登录或 cookie，待实机验证 |
| 指南 • 4K | csp_4KZhinan | 4K 专区候选；部分依赖网盘分享/APP 接口，可能需登录或 cookie，待实机验证 |
| 茉莉 • 4K | csp_HDmoli | 4K 专区候选；部分依赖网盘分享/APP 接口，可能需登录或 cookie，待实机验证 |
| 泡沫 • 4K | csp_Pomo | 4K 专区候选；部分依赖网盘分享/APP 接口，可能需登录或 cookie，待实机验证 |
| 爱盼 • 4K | csp_AiPan | 4K 专区候选；部分依赖网盘分享/APP 接口，可能需登录或 cookie，待实机验证 |
| 卡卡 • 4K | csp_KKPan | 4K 专区候选；部分依赖网盘分享/APP 接口，可能需登录或 cookie，待实机验证 |

## 说明

- 主列表只自动收录实测 ≥1080p 的直连采集候选；秒播/爬虫候选需实机验证后在 `config/verification.json` 人工标记 `verified: true`。
- 4K 专区为独立配置 `dist/family-4k.json`，属于试验田；其中秒播候选可能依赖网盘/APP 接口，未必开箱即用。
- 旧仓库的 69 个站点全部保留在主配置中；4K 专区只放 4K 相关站点。
