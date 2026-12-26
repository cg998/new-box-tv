# new-box-tv 构建报告

- 生成时间: 2026-12-26 23:40:17
- 主配置站点数: 72（基线 69 + 已验证新增 3）
- 4K 专区站点数: 18
- 首页: 独播 • 影视；兜底: lzzy

## 主列表新增候选状态

| 站点 | 类型 | 状态 | 成功率 | 真实高度(中位/最佳) | 码率kbps | 延迟ms | 说明 |
|---|---|---|---|---|---|---|---|
| 红牛资源 | collect | 已收录 | 3/3 | 1920x1080 / 1920x1080 | 2294 | 2930 | media playlist (no master RESOLUTION); AES-128 decrypted; segment ok | media playlist (no master RESOLUTION); AES-128 decrypted; segment ok; media playlist (no master RESOLUTION);  |
| 玉兔资源 | collect | 已收录 | 3/3 | 1920x1080 / 1920x1080 | 941 | 3023 | master best=540p/1500kbps; segment ok | master best=1280p/1500kbps; segment ok |
| 奇艺资源 | collect | 已收录 | 2/3 | 1920x1080 / 1920x1080 | 1072 | 2466 | media playlist (no master RESOLUTION); segment ok | probe exception: ReadTimeout(ReadTimeoutError("HTTPSConnectionPool(host='play.ly166.com', port=65): Read timed out. (read timeou |
| 影视 • 星光4K[直连] | collect | 稳定性不足 | 1/3 | 1920x1080 / 1920x1080 | 2152 | 7870 | master best=608p/800kbps; segment ok | API 请求失败: HTTPSConnectionPool(host='xkykmovie.com', port=443): Read timed out. (read timeout=8) | API 请求失败: HTTPSConnectionPool(host='xkykmov |
| 影视 • 天涯 | collect | 稳定性不足 | 1/3 | 1920x1080 / 1920x1080 | 269 | 3191 | API 请求失败: HTTPConnectionPool(host='tyyszy.com', port=80): Read timed out. | media playlist (no master RESOLUTION); segment ok |
| 影视 • 尤酷[直连] | collect | 本轮不可达 | 0/3 | -x- / -x- | - | None | API 请求失败: HTTPSConnectionPool(host='api.ukuapi88.com', port=443): Read timed out. | API 请求失败: HTTPSConnectionPool(host='api.ukuapi88.com', port=443): Read timed out. (read timeout= |
| 影视 • 建安 | collect | 未达稳定1080p | 3/3 | -x- / -x- | - | 1513 | 未取到 m3u8/mp4 播放地址 |
| 影视 • 暴風[直连] | collect | 本轮不可达 | 0/3 | -x- / -x- | - | None | API 请求失败: HTTPSConnectionPool(host='apibfzy.com', port=443): Read timed out. (read timeout=8) | API 请求失败: HTTPSConnectionPool(host='apibfzy.com', port=443): Read timed out. |
| 影视 • 巨量 | collect | 清晰度不足(中位) | 3/3 | 1920x800 / 1920x800 | 1153 | 2231 | media playlist (no master RESOLUTION); segment ok |
| 影视 • 无尽 | collect | 稳定性不足 | 1/3 | 1280x720 / 1280x720 | 99 | 13473 | API 请求失败: HTTPSConnectionPool(host='api.wujinapi.com', port=443): Read timed out. | master best=720p/0kbps; segment ok | probe exception: ConnectionError(ProtocolError('Connection  |
| 影视 • 最大 | collect | 稳定性不足 | 1/3 | 2542x1080 / 2542x1080 | 2968 | 1743 | master best=1080p/0kbps; segment ok; master best=1080p/0kbps; segment ok | API 请求失败: HTTPSConnectionPool(host='api.zuidapi.com', port=443): Read timed out. |
| 金牌 • 影视 | csp | candidate_manual | - | -x- / -x- | - | - | 秒播/爬虫源，脚本无法判定清晰度，需实机抽样后人工确认 |
| 看剧 • 影视 | csp | candidate_manual | - | -x- / -x- | - | - | 秒播/爬虫源，脚本无法判定清晰度，需实机抽样后人工确认 |
| 星辰 • 影视 | csp | candidate_manual | - | -x- / -x- | - | - | 秒播/爬虫源，脚本无法判定清晰度，需实机抽样后人工确认 |
| ikun资源 | collect | 本轮不可达 | 0/3 | -x- / -x- | - | None | API 请求失败: ('Connection aborted.', ConnectionResetError(10054, '远程主机强迫关闭了一个现有的连接。', None, 10054, None)) |
| 樱花资源 | collect | 本轮不可达 | 0/3 | -x- / -x- | - | None | API 请求失败: HTTPSConnectionPool(host='m3u8.apiyhzy.com', port=443): Max retries exceeded with url: /api.php/provide/vod/?ac=videolis |
| 如意资源 | collect | 本轮不可达 | 0/3 | -x- / -x- | - | None | API 请求失败: HTTPSConnectionPool(host='cj.rycjapi.com', port=443): Max retries exceeded with url: /api.php/provide/vod/?ac=videolist& |
| 速博资源 | collect | 本轮不可达 | 0/3 | -x- / -x- | - | None | API 请求失败: HTTPSConnectionPool(host='subocaiji.com', port=443): Max retries exceeded with url: /api.php/provide/vod/?ac=videolist&p |
| 牛牛资源 | collect | 清晰度不足(中位) | 2/3 | 1920x952 / 1920x1080 | 201 | 5637 | master best=1080p/0kbps; segment ok | probe exception: ReadTimeout(ReadTimeoutError("HTTPSConnectionPool(host='snv14.tscjzy.com', port=443): Read timed out. (read timeout=8)")) | m |
| 艾旦资源 | collect | 清晰度不足(中位) | 3/3 | 1920x800 / 1920x1080 | 952 | 2715 | master best=1080p/800kbps; segment ok; master best=1080p/800kbps; segment ok | master best=800p/800kbps; segment ok; media playlist (no master RESOLUTION); AES-128 decrypted; segme |
| 豪华资源 | collect | 稳定性不足 | 1/3 | 1920x1080 / 1920x1080 | 1064 | 5836 | API 请求失败: HTTPSConnectionPool(host='www.haohuazy.com', port=443): Read timed out. | media playlist (no master RESOLUTION); AES-128 decrypted; segment ok; media playlist (no master  |
| 柚子资源 | collect | 本轮不可达 | 0/3 | -x- / -x- | - | None | API 请求失败: HTTPSConnectionPool(host='api.yzzy-api.com', port=443): Max retries exceeded with url: /inc/api.php?ac=videolist&pg=1 (C |
| 橘猫采集 | collect | 本轮不可达 | 0/3 | -x- / -x- | - | None | API 请求失败: HTTPSConnectionPool(host='www.zitv.cc', port=443): Read timed out. (read timeout=8) |
| 旺仔资源 | collect | 本轮不可达 | 0/3 | -x- / -x- | - | None | API 请求失败: HTTPSConnectionPool(host='api.wwzy.tv', port=443): Max retries exceeded with url: /api.php/provide/vod/?ac=videolist&pg= |
| 无忧资源 | collect | 本轮不可达 | 0/3 | -x- / -x- | - | None | API 请求失败: Expecting value: line 1 column 1 (char 0) | API 请求失败: HTTPSConnectionPool(host='www.wyvod.com', port=443): Read timed out. (read timeout=8) |
| 豆瓣资源 | collect | 本轮不可达 | 0/3 | -x- / -x- | - | None | API 请求失败: ('Connection aborted.', ConnectionResetError(10054, '远程主机强迫关闭了一个现有的连接。', None, 10054, None)) |
| 飞马资源 | collect | 本轮不可达 | 0/3 | -x- / -x- | - | None | API 返回无 list（可能路径/参数不兼容或返回 XML） |
| 木耳资源 | collect | 本轮不可达 | 0/3 | -x- / -x- | - | None | API 请求失败: HTTPSConnectionPool(host='xml.heimuer.tv', port=443): Max retries exceeded with url: /api.php/provide/vod/?ac=videolist& |
| 闪电资源 | collect | 本轮不可达 | 0/3 | -x- / -x- | - | None | probe exception: ConnectionError(ProtocolError('Connection aborted.', RemoteDisconnected('Remote end closed connection without response'))) | probe exception: ReadTimeout(ReadTimeo |
| 秒播资源 | collect | 本轮不可达 | 0/3 | -x- / -x- | - | None | probe exception: ConnectionError(MaxRetryError('HTTPSConnectionPool(host=\'ppvod01.6g9ba6.com\', port=443): Max retries exceeded with url: /splitOut/20261226/1460007/V2026122621155 |
| 丫丫资源 | collect | 本轮不可达 | 0/3 | -x- / -x- | - | None | probe exception: ConnectTimeout(MaxRetryError("HTTPSConnectionPool(host='v14.rstuuv.com', port=443): Max retries exceeded with url: /yyv14/202510/18/nkDyPh7MJC21/video/index.m3u8 ( |
| 卧龙资源 | collect | 本轮不可达 | 0/3 | -x- / -x- | - | None | API 请求失败: HTTPSConnectionPool(host='collect.wolongzy.cc', port=443): Max retries exceeded with url: /api.php/provide/vod/?ac=video |
| 电影天堂采集 | collect | 本轮不可达 | 0/3 | -x- / -x- | - | None | API 请求失败: HTTPSConnectionPool(host='caiji.dyttzyapi.com', port=443): Max retries exceeded with url: /api.php/provide/vod?ac=videol |
| 大众资源 | collect | 清晰度不足(中位) | 2/3 | 1280x720 / 1280x720 | 2128 | 2261 | master best=720p/2000kbps; AES-128 decrypted; segment ok | API 请求失败: HTTPSConnectionPool(host='cdn.dzzyapi.com', port=443): Read timed out. (read timeout=8) |
| 第一资源 | collect | 稳定性不足 | 1/3 | 1920x1080 / 1920x1080 | 3606 | 2190 | API 请求失败: HTTPSConnectionPool(host='caiji.diyizy.net', port=443): Read timed out. | API 请求失败: HTTPSConnectionPool(host='caiji.diyizy.net', port=443): Read timed out. (read timeout= |
| 熊掌高清 | collect | 本轮不可达 | 0/3 | -x- / -x- | - | None | API 请求失败: HTTPSConnectionPool(host='xzcjz.com', port=443): Max retries exceeded with url: /api.php/provide/vod?ac=videolist&pg=1 ( |
| 小胡4K | collect | 本轮不可达 | 0/3 | -x- / -x- | - | None | API 请求失败: HTTPConnectionPool(host='xh1.xn--yetu07f.icu', port=80): Max retries exceeded with url: /api.php/provide/vod?ac=videolis |
| 初恋资源 | collect | 本轮不可达 | 0/3 | -x- / -x- | - | None | API 请求失败: 429 Client Error: Too Many Requests for url: https://video.adminqt.cn/api.php/provide/vod?ac=videolist&pg=1 |
| 无尽资源(me) | collect | 稳定性不足 | 1/3 | 1280x720 / 1280x720 | 99 | 9502 | master best=720p/0kbps; segment ok | API 请求失败: HTTPSConnectionPool(host='api.wujinapi.me', port=443): Read timed out. | API 请求失败: HTTPSConnectionPool(host='api.wujinapi.me', port=4 |
| 辣椒资源 | collect | 本轮不可达 | 0/3 | -x- / -x- | - | None | API 请求失败: HTTPSConnectionPool(host='apilj.com', port=443): Max retries exceeded with url: /api.php/provide/vod/?ac=videolist&pg=1  |
| 新浪资源 | collect | 本轮不可达 | 0/3 | -x- / -x- | - | None | API 请求失败: HTTPSConnectionPool(host='api.xinlangapi.com', port=443): Max retries exceeded with url: /xinlangapi.php/provide/vod?ac= |
| 四九资源 | collect | 本轮不可达 | 0/3 | -x- / -x- | - | None | API 请求失败: HTTPSConnectionPool(host='49zy1.com', port=443): Max retries exceeded with url: /api.php/provide/vod?ac=videolist&pg=1 ( |
| 可可资源 | collect | 本轮不可达 | 0/3 | -x- / -x- | - | None | API 请求失败: HTTPSConnectionPool(host='kekezy1.com', port=443): Max retries exceeded with url: /api.php/provide/vod?ac=videolist&pg=1 |
| 奇虎资源 | collect | 本轮不可达 | 0/3 | -x- / -x- | - | None | API 请求失败: HTTPSConnectionPool(host='caiji.qhzyapi.com', port=443): Max retries exceeded with url: /api.php/provide/vod?ac=videolis |
| 飞速资源 | collect | 本轮不可达 | 0/3 | -x- / -x- | - | None | API 请求失败: Expecting value: line 1 column 1 (char 0) |
| 索尼采集(suonizy.net) | collect | 本轮不可达 | 0/3 | -x- / -x- | - | None | API 请求失败: HTTPSConnectionPool(host='suonizy.net', port=443): Max retries exceeded with url: /api.php/provide/vod/?ac=videolist&pg= |
| 暴风影音(app.bfzyapi.com) | collect | 本轮不可达 | 0/3 | -x- / -x- | - | None | API 请求失败: HTTPSConnectionPool(host='app.bfzyapi.com', port=443): Max retries exceeded with url: /api.php/provide/vod?ac=videolist& |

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
