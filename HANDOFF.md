# new-box-tv 项目交接与进度恢复文档

> 更新时间：2026-12-26 23:45（北京时间）
> 用途：下次会话/换模型/隔天继续时，先读本文件即可恢复全部决策、现状、数据位置和下一步。

## 0. 一句话现状

- 新仓库 **cg998/new-box-tv** 已创建并公开，当前已整合旧仓库 69 站 + 社区 36 个家庭向直连候选，完成 3 轮可用性/稳定性/真实分辨率探测，**红牛、玉兔、奇艺** 3 个直连源转正进入主列表（`dist/family.json` 共 72 站）。
- 仓库已由 `cg998/new-box-b` 正式改名为 `cg998/new-box-tv`（2026-12-26 晚），本地目录、git remote、README、脚本、配置说明与本文件均已同步更新。
- **红牛资源、玉兔资源已同步到旧仓库 cg998/TvBox 的 `my_sites.json`**，旧仓库 Actions 已重新生成并部署，旧接口现 73 站（`hongniu`、`yutu` 已包含）。
- 壳子路线已定：**只做蜂蜜/FongMi 系**（`FongMi/TV`，GPL-3.0），不再做 TVBox 壳；NewBox 只参考简约界面布局，不使用其闭源 APK。
- 4K 专区结论：新增 14 个 4K 候选几乎全是**网盘分享/网盘搜索类**，只在蜂蜜/FongMi 登录网盘后可能可用，TVBox/NewBox 经典壳基本不可用；4K 专区仍是试验田，未实机验证。

## 1. 已定决策（不要再反复）

1. 旧仓库 `cg998/TvBox` 继续给父母用；新仓库 `cg998/new-box-tv` 独立演进，暂时公开。
2. 主列表目标：**稳定 1080p+，免登录可直连**；4K 单独专区（蜂蜜网盘型）。
3. 旧仓库全部 69 个站点、所有分类（短剧/体育/儿童/戏曲/养生/APP 逆向/盘搜等）全部保留，不删减。
4. 壳子只基于蜂蜜/FongMi；NewBox 仅参考布局；不做 TVBox 壳。
5. 新直连源先在 `new-box-tv` 实测转正，连续稳定后才考虑同步旧仓库；本轮已同步红牛、玉兔，奇艺暂留新仓库。
6. 社区源只作为候选池，不整包照搬；成人/擦边源不进家庭仓库。

## 2. 仓库与本地路径

| 项目 | 位置 / 状态 |
|---|---|
| 新仓库 GitHub | https://github.com/cg998/new-box-tv （public） |
| 新仓库本地 | `E:\AI_APP\codex\codex\new-box-tv` |
| 新仓库最新已推提交 | 改名提交见 `git log -1`；此前为 `4206e55` docs: 添加项目交接与进度恢复文档，`e2af576` feat: 整合社区直连候选并完成三轮可用性/清晰度探测 |
| 旧仓库 GitHub | https://github.com/cg998/TvBox （public，父母用） |
| 旧仓库本地参考克隆 | `E:\AI_APP\codex\codex\_ref\TvBox`（浅克隆；本地 commit `502b078` 未推送成功，远端已由 API 更新，**以远端为准**，下次改旧仓库前先重新克隆/reset） |
| 旧仓库最新远端提交 | `9cb651a` chore: 自动筛选更新源 2026-12-26（其父提交 `ee84bb8` 为置顶源新增红牛/玉兔） |
| 旧仓库 Actions #31 | 已 success（2026-12-26 15:26 UTC），已重新生成 dist 并执行 deploy_cos |
| 旧仓库当前接口 | `dist/my_interface.json` 73 站；第 16 位 `hongniu` 红牛资源、第 17 位 `yutu` 玉兔资源 |
| 原手机 APK | `E:\AI_APP\codex\base.apk`（NewBox 2.0.5，仅分析，未改） |
| 参考资料（不跟踪） | `E:\AI_APP\codex\codex\_ref\`：qist_spider.jar、qist_jsm.json、community/ 社区配置、community_probe.json、probe_run_3rounds_v2.log、dex_summary.txt 等 |

## 3. 新仓库当前文件与数量

```text
new-box-tv/
  README.md
  HANDOFF.md                      ← 本文件
  config/
    infra.json                    旧仓库基础设施（spider/parses/lives/rules/doh 等）
    baseline_sites.json           旧仓库 69 站全量基线
    core.json                     旧仓库 9 个置顶自用源
    candidates_main.json          47 个候选 = 44 直连采集 + 3 个 csp 人工候选
    candidates_4k.json            14 个 4K csp 候选（全部网盘/分享型）
    verification.json             44 个直连候选的 3 轮探测结果（含每轮 runs 明细）
    policy.json                   首页/优先级/收录策略
  scripts/
    probe_collect.py              直连探测：API + m3u8 声明 + 首分片 PyAV 真实宽高 + AES-128 解密 + 多轮
    build.py                      生成 dist/family.json、dist/family-4k.json、dist/report.md
  dist/
    family.json                   72 站（基线 69 + 转正 3）
    family-4k.json                18 站（基线 4K 3 + 14 候选 + 量子兜底）
    report.md                     构建与逐候选状态
```

### 当前 `dist/family.json` 顺序要点

`独播影视, 瓜子影视, 双星, 1905, 即刻, 移动, 红牛资源, 玉兔资源, 奇艺资源, lzzy(量子), ...旧仓库其余站点`

- 首页仍是独播（分类最全，照顾父母）；量子是兜底。
- 三个新转正源插在优先组之后、旧置顶源之前。

### 运行命令

```powershell
cd E:\AI_APP\codex\codex\new-box-tv
python -m pip install requests av cryptography   # 首次
python scripts\probe_collect.py --rounds 3 --interval 10 --workers 12 --timeout 8
python scripts\build.py
```

- `verification.json` 中直连记录字段：`ok_rounds/rounds_total/success_rate/stability`、`actual_width/actual_height`（最佳）、`actual_width_median/actual_height_median`（中位）、`actual_bitrate_kbps`、`declared_height/bandwidth`、`verified`、`runs[]`。
- 转正规则（v0.2）：成功率 ≥60%（3 轮至少 2 轮成功）且成功轮次真实分辨率中位数 ≥1920×1080（横屏），`verified: true`；`build.py` 只认 `verified`。
- `probe_collect.py` 会优先从 `ac=list` 分类中选“电影/动作片/剧情片/动漫电影…”取样，避免首页最新全是竖屏短剧导致误判；对竖屏 1080×1920 不算横屏 1080p。

## 4. 关键分析结论

### 4.1 NewBox APK（base.apk）结论

- 应用名 `NewBox`，包名 `com.truthvision.homecare.nb.bn`，版本 `2.0.5`（versionCode 123），minSdk 26 / targetSdk 28，主 Activity `com.github.tvbox.osc.ui.activity.SplashActivity`。
- SHA-256：`2E21924A86393A2C1CEAE2AAFC94538CDB8DD4DF3D8F4B71501638D6B80C0AC8`，约 119MB。
- 360 加固（`.jgapp`、`libjiagu*.so`、`libjgcxi_a64.so`）；大量广告 SDK（穿山甲/广点通/快手/百度/倍孜/Octopus/Mobads Viva）；权限偏多（QUERY_ALL_PACKAGES、REQUEST_INSTALL_PACKAGES、READ_PHONE_STATE、定位/相机/蓝牙等）。
- 结论：**商业闭源加固广告壳，只能当测试客户端，不能当二创底座**。壳子只做 FongMi/蜂蜜。

### 4.2 4K 资源为什么“不可用”

qist 的 `spider.jar` 反查（`_ref/dex_summary.txt`）结论：

- 新增 14 个 4K 候选全部是网盘分享/网盘搜索型，不是直连 m3u8：
  - 玩偶 Wogg：HTML 采集 + Pan 助手输出链接；
  - PanWebShare（快映/木偶/闪电/多多/虎斑）、PanWebShareHJ（花卷）：网盘分享解析；
  - SeedHub（种子）、Qiwei（七味）、HDmoli（茉莉）、Pomo（泡沫）、BanYunDao（搬运）、4KZhinan（指南）、AiPan（爱盼）、KKPan（卡卡）：均返回夸克/UC/阿里/百度/迅雷/天翼/123/光鸭/移动等网盘链接。
- 旧基线里的“4K”：
  - `即刻 Jike` 实际也是网盘搜索型（`api.uuuka.com`，返回 source_link + 网盘图标）；
  - `移动 Yidong4K` API `vidsite.cloudseekr.com` 直接返回 `resUrl`，是少数直连播放型；
  - `双星 ShuangXing` 是普通 HTML 采集，非 Pan 类，直链/下载需实测。
- 在 TVBox/NewBox 经典壳上：这些网盘源没有内置网盘播放能力，表现为有片名点开不能播/未登录 → 体感“不可用”。
- 在蜂蜜/FongMi 上：有条件可用，需要配置中心逐个登录/扫码绑定网盘、新版需先做备份并允许写盘权限（qist issue #109），分享会失效、账号会风控；朋友用内置壳要各自登录自己的网盘。
- 4K 专区当前仍是 `dist/family-4k.json`（18 站，未实机验证）。后续如需拆分：`family-4k-pan.json`（蜂蜜网盘）与 `family-4k-direct.json`（直连子集）。

### 4.3 qist spider.jar 与社区 csp 类兼容性

- 当前 qist `spider.jar` 约 173 个 spider 类；支持我们已有的 Wogg/PanWebShare/SeedHub/Qiwei/HDmoli/Pomo/4KZhinan/AiPan/KKPan/BanYunDao/Libvio/Jpys 等。
- 社区高频的 `csp_WoGG`、`csp_AiNew*Guard`（立播/蜡笔/玩偶/木偶/花卷/七味/原盘/观影/快影/剧透/盘库/蜗牛/逸动/盘迷…）、`csp_LibvioGuard`、`csp_Duopan`、`csp_Netfixtv`、`csp_NanGua`、`csp_AppSxGuard`、`csp_AppTT`、`csp_Auete`、`csp_Bttwoo`、`csp_Kekys`、`csp_KkSs`、`csp_LiteApple`、`csp_Mp4Mov`、`csp_NewCz`、`csp_Nmyswv`、`csp_SixV`、`csp_XPath`、`csp_Zxzj` 等**不在 qist jar 里**，直接复制站点配置会失败。
- qist jar 里可用的社区新类只有 `Bili`、`AppYsV2` 等少数（偏内容/APP，不是主高清）；本次未加入主列表。

### 4.4 社区仓库调研记录

- `Lightconer/tvbox-ysc-config`：聚合肥猫、饭太硬、王二小、老刘备、小马、讴歌、4K小盒子、小盒子单仓、拾光、挺好；今日 9/10 成功；`output/4k.json` 53 站，但混了 2K/App/直播/短剧/网盘/盘搜，不是纯 4K。
- `hmz0123/hmz-auto-iptv-sources`：322 全量 / 42 精简 / 16 网盘；真播放测速、14 天健康、成人过滤、lite/pan 分版，工程方法最值得参考。
- `WLXDWSS/FongMi-Dict`：1171 站 + 22 条线路，jar md5/ext 校验，适合当候选字典，不适合整包进家庭主列表。
- `jovian-zhibai/tvbox-sync-config`：20 源聚合、1825 站、health.json；可参考健康统计。
- `anaer/Meow`：77 个纯直连 API，但混有成人/擦边（带 *），只取家庭向子集。
- `cluntop/tvbox`：box 110 / fun 87 / jsm 79；直连候选多。
- `niubihu1/tvbox`：198 站，营销口号多，需实测。
- 社区品牌上游：肥猫、饭太硬、王二小、老刘备、小马、讴歌、4K小盒子、小盒子单仓、拾光多仓、挺好分享、刺桐。

## 5. 本轮直连源测试结果（2026-12-26，开发机网络）

探测 44 个直连候选，3 轮，timeout 8s，workers 12，间隔 10s。

### 转正（verified=true，3 个）

| 站点 | api | 成功率 | 真实分辨率（中位/最佳） | 实测码率 | API 延迟 | 备注 |
|---|---|---|---|---|---|---|
| 红牛资源 | `https://www.hongniuzy2.com/api.php/provide/vod/` | 3/3 | 1920×1080 / 1920×1080 | 约 2.3Mbps（首分片估算，一轮） | 约 2.9s | AES-128 解密后实测；最稳 |
| 玉兔资源 | `https://apiyutu.com/api.php/provide/vod/` | 3/3 | 1920×1080 / 1920×1080 | 约 0.94Mbps | 约 3.0s | 稳定 1080p，码率偏低，普通 1080p |
| 奇艺资源 | `https://iqiyizyapi.com/api.php/provide/vod/` | 2/3 | 1920×1080 / 1920×1080 | 约 1.07Mbps | 约 2.5s | 两轮成功均 1080p，一轮播放域名超时 |

### 未转正但有参考价值

- 星光4K[直连]（`xkykmovie.com/api/maccms`）：1/3，1920×1080；master 标称 608p 但真实分片 1080p，两轮 API 超时，需国内复测。
- 天涯（`tyyszy.com`）：1/3，1920×1080。
- 最大（`api.zuidapi.com`）：1/3，2542×1080。
- 豪华（`www.haohuazy.com`）：1/3，1920×1080。
- 第一（`caiji.diyizy.net`）：1/3，1920×1080。
- 牛牛（`api.niuniuzy.me`）：2/3，中位 1920×952 / 最佳 1920×1080（一轮 1080p、一轮 824p）。
- 艾旦（`www.lovedan.net`）：3/3，中位 1920×800 / 最佳 1920×1080（电影分类：1 轮 1080p、2 轮 800p）；首轮若取最新是竖屏短剧，不可作为横屏高清依据。
- 巨量（`api.juliang.live`）：3/3，1920×800（实际 800p，未达 1080p）。
- 大众（`cdn.dzzyapi.com`）：2/3，真实 1280×720；master 标称 1280p 但 AES 解密后分片只有 720p，是“标称高清”的典型反例。
- 无尽 / 无尽(me)：可达轮次实际 720p。
- 建安（`154.219.117.232:9981`）：API 3/3 可达，但未取到 m3u8/mp4。
- 其余 29 个候选在开发机网络 3 轮均不可达（超时/连接重置/429 等），**不等于源已死**；开发机网络对国内站不稳定，需国内探针复测。

### 重要口径

- 码率是首分片大小/时长估算，仅参考；真实分辨率由 PyAV 读取首分片，可信度更高。
- 3 轮约半小时内短测 ≠ 连续 7 天稳定；旧仓库同步属于“实测表现好先上线观察”，后续仍需关注。
- 开发机网络表现差，可能是跨境/链路问题；不要因 0/3 就永久删除候选。

## 6. 旧仓库同步记录

- 已在旧仓库 `my_sites.json` 末尾新增：
  - `key: hongniu` / `name: 红牛资源` / `api: https://www.hongniuzy2.com/api.php/provide/vod/`
  - `key: yutu` / `name: 玉兔资源` / `api: https://apiyutu.com/api.php/provide/vod/`
- 旧仓库远端提交：`ee84bb8`（置顶源新增），随后 Actions #31（workflow_dispatch）成功，自动生成 `9cb651a`（chore: 自动筛选更新源 2026-12-26）。
- 已验证旧仓库 `dist/my_interface.json`：73 站，`hongniu` 位于第 16、`yutu` 第 17；首页/兜底逻辑未变（独播优先、量子兜底）。
- 旧仓库本地 `_ref/TvBox` 仍是本地提交 `502b078`（push 时 github.com 连接重置，未推送成功）；远端已通过 API 更新，下次操作旧仓库前请重新 clone 或 reset 到远端最新，避免冲突。
- 奇艺资源未同步旧仓库：2/3 稳定、一轮超时、码率约 1.07Mbps，继续在新仓库观察；玉兔已同步，因为 3/3 稳定且真实 1080p（码率偏低但可接受）。

## 7. 下一步待办（按优先级）

1. **旧仓库观察**：后续每日体检关注 `hongniu`、`yutu` 是否稳定；若旧仓库 COS 部署后续需要确认，可查看 Actions #31 日志。
2. **国内探针/每日健康**：目前只有开发机 3 轮数据。建议用腾讯云 SCF（每日定时，费用极低）或家里旧手机/常开设备跑 `probe_collect.py`，积累 7 天健康历史；重点复测 29 个 0/3 候选以及星光4K/天涯/最大/豪华/第一/牛牛/艾旦/巨量/大众。
3. **4K 专区实机验证**：在蜂蜜/FongMi 上逐个测 14 个网盘候选，记录游客可播/需登录平台/失效/清晰度，再决定 `family-4k-pan.json` 与 `family-4k-direct.json` 拆分；不要直接相信“4K”名称。
4. **FongMi/TV 壳方案**：只做蜂蜜/FongMi 系；NewBox 只参考简约布局；先验证 FongMi/TV 构建（注意 Media3/MPV AAR 依赖），再做 H1 换名/图标/默认配置/内置兜底/自签，自动换源和网盘能力原生保留。
5. **新仓库部署**：`new-box-tv` 目前只提交了 `dist` 配置，尚未把 jar 镜像到自有 COS；raw GitHub 的 csp jar 在国内可能拉不到。后续把 `deploy_cos.py` 迁到新仓库，使用新 key 前缀（如 `new-box-tv/`）并配置新仓库 Secrets；不要覆盖旧仓库 `my_interface.json`。
6. **可选**：评估社区饭太硬/hmz 的 jar（Guard/AiNew* 类）是否值得引入；当前 qist jar 不含这些类，不建议直接复制社区 csp 配置。
7. **安全/合规提醒**：社区配置含成人/广告/营销源，只做候选池；不要整包导入。旧仓库/新仓库都无密钥入库。

## 8. 关键文件索引

- 新仓库构建报告：`new-box-tv/dist/report.md`
- 新仓库验证明细：`new-box-tv/config/verification.json`
- 新仓库候选池：`new-box-tv/config/candidates_main.json`、`candidates_4k.json`
- 新仓库策略：`new-box-tv/config/policy.json`
- 探测日志：`_ref/probe_run_3rounds_v2.log`
- 社区配置缓存：`_ref/community/<owner>__<repo>/...`
- qist jar 反查摘要：`_ref/dex_summary.txt`
- 社区 jar：`_ref/qist_spider.jar`、`_ref/hmz_custom_spider.jar`
- 旧仓库远端：https://github.com/cg998/TvBox （最新 `9cb651a`）
- 新仓库远端：https://github.com/cg998/new-box-tv （原 `cg998/new-box-b` 已改名；最新提交见 `git log -1`）

## 9. 恢复会话时建议先做的事

1. `git -C E:\AI_APP\codex\codex\new-box-tv log --oneline -3` 看最新提交。
2. 读本文件 + `new-box-tv/dist/report.md` + `new-box-tv/README.md`。
3. 如需继续测试，直接运行 `probe_collect.py`（可加 `--only 红牛` 等先验证脚本），再 `build.py`。
4. 如需改旧仓库，先重新克隆 `cg998/TvBox` 到干净目录，不要直接用可能过期的 `_ref/TvBox`。
