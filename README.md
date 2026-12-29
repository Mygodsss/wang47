<div align="center">

# ⚡ QX · Shadowrocket 双端同步配置仓 (纯个人自用，请自行承担风险)

**专为 Web3 交易合规 · 前沿 AI 助手 · 全球流媒体解锁 · 纯净去广告 深度调优**

![Platform](https://img.shields.io/badge/Platform-Quantumult%20X%20%7C%20Shadowrocket-007AFF?style=flat-square&logo=apple)
![Auto Sync](https://img.shields.io/badge/Auto%20Sync-Daily%20UTC%2B8-30D158?style=flat-square)
![Anti Downgrade](https://img.shields.io/badge/Guard-双端同步防降级自检-FF9F0A?style=flat-square)

> 🕒 **最近自动编译**：<!-- SYNC_TIME_START -->`2026-12-29 19:24:36 (UTC+8)`<!-- SYNC_TIME_END --> ｜ 📦 **去重聚合总规则**：<!-- TOTAL_RULES_START -->`12,474` 条<!-- TOTAL_RULES_END -->

</div>

---

## 🚀 极速上手

> ⚠️ 导入全套配置会覆盖客户端当前配置，首次使用建议先备份。

- **Quantumult X 全套配置**（含交互体检 + 去广告重写）：
  ```text
  https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/Profiles/QuantumultX.conf
  ```
- **Shadowrocket（小火箭）同款配置**（策略组与分流实时同步）：
  ```text
  https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/Profiles/Shadowrocket.conf
  ```

<details>
<summary><b>📦 仅需单文件全量规则？点此展开（需本机含同名策略组）</b></summary>
<br>

- **Quantumult X**：`https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/all.list`
- **Shadowrocket**：`https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/all.list`

</details>

**导入后只需 2 步：**
1. 在 **「节点资源」** 添加机场订阅，配置会自动按地区归类测速并剔除流量/到期提示节点；
2. 首页所有策略组均可一键切 `direct` 或指定地区；如需去广告，安装并信任 **MitM CA 证书** 后开启「重写」与「MitM」总开关即可。

---

## 🛠️ 五大交互式节点深度体检面板

主配置已内置并发节点诊断引擎，在 Quantumult X 首页**长按任意策略组或节点**，即可一键发起实时体检：

<!-- TOOLS_TABLE_START -->
| 体检组件 | 图标 | 检测维度说明 | 脚本源码 |
| :--- | :---: | :--- | :---: |
| **AI智能助手诊断** | 🤖 | ChatGPT、Claude、Gemini、Muse 等主流前沿 AI 可用性与区域并发体检 | [查看源码](Scripts/ai-check/ai-check.js) |
| **交易所合规排查** | 🪙 | 全球 11 大主流 Web3 交易所真实 API 连通性与地区合规并发体检 | [查看源码](Scripts/crypto-check/crypto-check.js) |
| **Google送中排查** | 🔍 | Google 搜索归属地、原生 IP 未送中判定与风控验证码诊断 | [查看源码](Scripts/google-check/google-check.js) |
| **节点纯净度详情** | 🛡️ | 五维深度纯净度旗舰体检、AS 归属纠偏、原生住宅与机房判定 | [查看源码](Scripts/server-info-pure/server-info-pure.js) |
| **流媒体解锁查询** | 🎬 | Netflix、YouTube、TikTok 等全球版权与原生解锁检测 | [查看源码](Scripts/streaming-ui-check/streaming-ui-check.js) |
<!-- TOOLS_TABLE_END -->

---

## 🌐 业务分流与优先级清单

<details>
<summary><b>🗂️ 点击展开：查看 35 项分流规则分类订阅直链（QX / 小火箭）</b></summary>
<br>

<!-- ROUTING_CATS_START -->
#### 🤖 前沿 AI 与智能体

| 服务名称 | 规则条数 | 默认策略组 | QX 订阅直链 | 小火箭订阅直链 |
| :--- | :---: | :---: | :---: | :---: |
| ✨ Gemini & Antigravity | `44` 条 | `AI-Auto` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/gemini.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/gemini.list) |
| 🤖 OpenAI & Claude | `46` 条 | `AI-Auto` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/openai.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/openai.list) |
| 🎨 Muse AI & Meta | `32` 条 | `AI-Auto` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/muse.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/muse.list) |
| ⚡ Other AI (Grok/Cursor/Poe) | `26` 条 | `AI-Auto` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/otherai.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/otherai.list) |

#### 🪙 Web3 与加密货币

| 服务名称 | 规则条数 | 默认策略组 | QX 订阅直链 | 小火箭订阅直链 |
| :--- | :---: | :---: | :---: | :---: |
| 🪙 欧易 OKX 交易所 | `12` 条 | `okx` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/okx.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/okx.list) |
| 🪙 币安 Binance 交易所 | `50` 条 | `binance` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/binance.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/binance.list) |
| 🪙 Bybit 交易所 | `22` 条 | `bybit` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/bybit.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/bybit.list) |
| 🪙 Bitget 交易所 | `5` 条 | `bitget` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/bitget.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/bitget.list) |
| 🪙 Gate.io 交易所 | `12` 条 | `gate` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/gate.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/gate.list) |
| ⛓️ Web3 钱包与基础设施 | `161` 条 | `crypto` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/crypto.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/crypto.list) |

#### 🎬 海外流媒体与短视频

| 服务名称 | 规则条数 | 默认策略组 | QX 订阅直链 | 小火箭订阅直链 |
| :--- | :---: | :---: | :---: | :---: |
| 🎬 油管 YouTube (含推流CDN) | `196` 条 | `海外视频` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/youtube.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/youtube.list) |
| 🍿 奈飞 Netflix 影音 | `1,158` 条 | `海外视频` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/netflix.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/netflix.list) |
| 📺 海外主流流媒体合集 | `2,334` 条 | `海外视频` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/globalmedia.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/globalmedia.list) |
| 🎵 TikTok 国际版短视频 | `67` 条 | `TikTok` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/tiktok.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/tiktok.list) |

#### 🔍 Google 全家桶生态

| 服务名称 | 规则条数 | 默认策略组 | QX 订阅直链 | 小火箭订阅直链 |
| :--- | :---: | :---: | :---: | :---: |
| 🌐 Google 翻译 (内置与邮箱翻译专用) | `5` 条 | `台湾节点` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/translate.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/translate.list) |
| 🔍 Google 搜索与基础生态 | `719` 条 | `google` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/google.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/google.list) |
| 🗺️ 谷歌地图与瓦片切片 | `10` 条 | `google` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/googlemaps.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/googlemaps.list) |
| 💾 Google 云端硬盘 Drive | `8` 条 | `google` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/googledrive.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/googledrive.list) |
| 📞 Google Voice 虚拟号码 | `5` 条 | `google` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/googlevoice.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/googlevoice.list) |

#### ✈️ 社交通讯与社区

| 服务名称 | 规则条数 | 默认策略组 | QX 订阅直链 | 小火箭订阅直链 |
| :--- | :---: | :---: | :---: | :---: |
| ✈️ 电报 Telegram 通讯 | `50` 条 | `telegram` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/telegram.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/telegram.list) |
| 🐦 推特 Twitter / X | `34` 条 | `AI-Auto` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/twitter.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/twitter.list) |
| 💬 Discord 语音社区 | `29` 条 | `全球代理` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/discord.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/discord.list) |
| 🤖 红迪 Reddit 社区 | `14` 条 | `全球代理` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/reddit.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/reddit.list) |

#### 💻 开发者、金融与海外生态

| 服务名称 | 规则条数 | 默认策略组 | QX 订阅直链 | 小火箭订阅直链 |
| :--- | :---: | :---: | :---: | :---: |
| 🐙 GitHub 与开源 CDN | `31` 条 | `AI-Auto` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/github.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/github.list) |
| 🐳 Docker 容器与镜像源 | `7` 条 | `全球代理` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/docker.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/docker.list) |
| 💻 微软服务与 Office | `669` 条 | `全球代理` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/microsoft.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/microsoft.list) |
| 🏦 Wise 跨境汇款 | `4` 条 | `马来节点` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/wise.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/wise.list) |
| 💳 Stripe 跨境支付网关 | `4` 条 | `全球代理` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/stripe.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/stripe.list) |
| 💳 贝宝 PayPal 国际支付 | `247` 条 | `AI-Auto` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/paypal.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/paypal.list) |
| 🍎 Apple 海外受限服务 | `44` 条 | `全球代理` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/appleproxy.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/appleproxy.list) |

#### 🍎 苹果与境内直连修正

| 服务名称 | 规则条数 | 默认策略组 | QX 订阅直链 | 小火箭订阅直链 |
| :--- | :---: | :---: | :---: | :---: |
| 🍎 苹果官方生态服务 | `1,880` 条 | `苹果服务` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/apple.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/apple.list) |
| 🏦 香港银行与金融直连 | `39` 条 | `direct` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/hkbanks.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/hkbanks.list) |
| 💬 微信与腾讯直连通信 | `43` 条 | `direct` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/wechat.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/wechat.list) |
| 🛡️ 节点防断流与系统修正 | `12` 条 | `direct` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/unbreak.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/unbreak.list) |
| 🇨🇳 大陆直连域名大合集 | `3,753` 条 | `direct` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/china.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/china.list) |

#### 🚫 隐私与广告追踪过滤

| 服务名称 | 规则条数 | 默认策略组 | QX 订阅直链 | 小火箭订阅直链 |
| :--- | :---: | :---: | :---: | :---: |
| 🚫 广告与行为追踪拦截 (秋风轻量) | `1,031` 条 | `reject` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/advertising.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/advertising.list) |
| 🛡️ 苹果原生隐私与遥测拦截 (HaGeZi) | `97` 条 | `reject` | [`QX`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/QuantumultX/privacy.list) | [`Shadowrocket`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@main/rule/Shadowrocket/privacy.list) |
<!-- ROUTING_CATS_END -->

</details>

<details>
<summary><b>📋 点击展开：查看全量 37 项规则执行优先级顺序总表</b></summary>
<br>

<!-- RULE_TABLE_START -->
| 匹配顺位 | 分流业务标签 | 规则行数 | 默认绑定策略 | 仓库路径 |
| :---: | :--- | :---: | :---: | :---: |
| `01` | 🌐 Google 翻译 (内置与邮箱翻译专用) | `5` 条 | `台湾节点` | [查看文件](rule/QuantumultX/translate.list) |
| `02` | ✨ Gemini & Antigravity | `44` 条 | `AI-Auto` | [查看文件](rule/QuantumultX/gemini.list) |
| `03` | 🤖 OpenAI & Claude | `46` 条 | `AI-Auto` | [查看文件](rule/QuantumultX/openai.list) |
| `04` | 🎨 Muse AI & Meta | `32` 条 | `AI-Auto` | [查看文件](rule/QuantumultX/muse.list) |
| `05` | ⚡ Other AI (Grok/Cursor/Poe) | `26` 条 | `AI-Auto` | [查看文件](rule/QuantumultX/otherai.list) |
| `06` | 🛡️ 节点防断流与系统修正 | `12` 条 | `direct` | [查看文件](rule/QuantumultX/unbreak.list) |
| `07` | 🚫 广告与行为追踪拦截 (秋风轻量) | `1,031` 条 | `reject` | [查看文件](rule/QuantumultX/advertising.list) |
| `08` | 🛡️ 苹果原生隐私与遥测拦截 (HaGeZi) | `97` 条 | `reject` | [查看文件](rule/QuantumultX/privacy.list) |
| `09` | 🪙 欧易 OKX 交易所 | `12` 条 | `okx` | [查看文件](rule/QuantumultX/okx.list) |
| `10` | 🪙 币安 Binance 交易所 | `50` 条 | `binance` | [查看文件](rule/QuantumultX/binance.list) |
| `11` | 🪙 Bybit 交易所 | `22` 条 | `bybit` | [查看文件](rule/QuantumultX/bybit.list) |
| `12` | 🪙 Bitget 交易所 | `5` 条 | `bitget` | [查看文件](rule/QuantumultX/bitget.list) |
| `13` | 🪙 Gate.io 交易所 | `12` 条 | `gate` | [查看文件](rule/QuantumultX/gate.list) |
| `14` | ⛓️ Web3 钱包与基础设施 | `161` 条 | `crypto` | [查看文件](rule/QuantumultX/crypto.list) |
| `15` | 🎬 油管 YouTube (含推流CDN) | `196` 条 | `海外视频` | [查看文件](rule/QuantumultX/youtube.list) |
| `16` | 🍿 奈飞 Netflix 影音 | `1,158` 条 | `海外视频` | [查看文件](rule/QuantumultX/netflix.list) |
| `17` | 🎵 TikTok 国际版短视频 | `67` 条 | `TikTok` | [查看文件](rule/QuantumultX/tiktok.list) |
| `18` | 📺 海外主流流媒体合集 | `2,334` 条 | `海外视频` | [查看文件](rule/QuantumultX/globalmedia.list) |
| `19` | ✈️ 电报 Telegram 通讯 | `50` 条 | `telegram` | [查看文件](rule/QuantumultX/telegram.list) |
| `20` | 🐦 推特 Twitter / X | `34` 条 | `AI-Auto` | [查看文件](rule/QuantumultX/twitter.list) |
| `21` | 💬 Discord 语音社区 | `29` 条 | `全球代理` | [查看文件](rule/QuantumultX/discord.list) |
| `22` | 🤖 红迪 Reddit 社区 | `14` 条 | `全球代理` | [查看文件](rule/QuantumultX/reddit.list) |
| `23` | 🗺️ 谷歌地图与瓦片切片 | `10` 条 | `google` | [查看文件](rule/QuantumultX/googlemaps.list) |
| `24` | 📞 Google Voice 虚拟号码 | `5` 条 | `google` | [查看文件](rule/QuantumultX/googlevoice.list) |
| `25` | 💾 Google 云端硬盘 Drive | `8` 条 | `google` | [查看文件](rule/QuantumultX/googledrive.list) |
| `26` | 🔍 Google 搜索与基础生态 | `719` 条 | `google` | [查看文件](rule/QuantumultX/google.list) |
| `27` | 🐙 GitHub 与开源 CDN | `31` 条 | `AI-Auto` | [查看文件](rule/QuantumultX/github.list) |
| `28` | 🐳 Docker 容器与镜像源 | `7` 条 | `全球代理` | [查看文件](rule/QuantumultX/docker.list) |
| `29` | 💻 微软服务与 Office | `669` 条 | `全球代理` | [查看文件](rule/QuantumultX/microsoft.list) |
| `30` | 🏦 Wise 跨境汇款 | `4` 条 | `马来节点` | [查看文件](rule/QuantumultX/wise.list) |
| `31` | 💳 贝宝 PayPal 国际支付 | `247` 条 | `AI-Auto` | [查看文件](rule/QuantumultX/paypal.list) |
| `32` | 💳 Stripe 跨境支付网关 | `4` 条 | `全球代理` | [查看文件](rule/QuantumultX/stripe.list) |
| `33` | 🏦 香港银行与金融直连 | `39` 条 | `direct` | [查看文件](rule/QuantumultX/hkbanks.list) |
| `34` | 🍎 Apple 海外受限服务 | `44` 条 | `全球代理` | [查看文件](rule/QuantumultX/appleproxy.list) |
| `35` | 🍎 苹果官方生态服务 | `1,880` 条 | `苹果服务` | [查看文件](rule/QuantumultX/apple.list) |
| `36` | 💬 微信与腾讯直连通信 | `43` 条 | `direct` | [查看文件](rule/QuantumultX/wechat.list) |
| `37` | 🇨🇳 大陆直连域名大合集 | `3,753` 条 | `direct` | [查看文件](rule/QuantumultX/china.list) |
<!-- RULE_TABLE_END -->

</details>

---

## 🧹 应用净化与重写模块 (`[rewrite_remote]`)

<details>
<summary><b>✨ 点击展开：15 项 Quantumult X 专属重写订阅清单</b></summary>
<br>

<!-- REWRITE_TABLE_START -->
| 模块功能说明 | 类型 | 默认开关 | 独立远程订阅直链 |
| :--- | :---: | :---: | :--- |
| **🗺️ 高德地图去广告与首页精简** | `CONF` | ✅ 默认启用 | [`AmapAds.conf`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@b0a66b8/rewrite/QuantumultX/AmapAds.conf) |
| **📱 微信小程序去广告与纯净体验** | `CONF` | ✅ 默认启用 | [`Applet.conf`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@b0a66b8/rewrite/QuantumultX/Applet.conf) |
| **🌤️ 彩云天气去广告与免打扰** | `CONF` | ✅ 默认启用 | [`CaiYunAds.conf`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@b0a66b8/rewrite/QuantumultX/CaiYunAds.conf) |
| **🐟 闲鱼去广告与推荐流净化** | `CONF` | ✅ 默认启用 | [`GoofishAds.conf`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@b0a66b8/rewrite/QuantumultX/GoofishAds.conf) |
| **🛡️ 谷歌人机验证自动放行** | `SNIPPET` | ⏸️ 按需开启 | [`GoogleCAPTCHA.snippet`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@b0a66b8/rewrite/QuantumultX/GoogleCAPTCHA.snippet) |
| **🔍 Q-Search 浏览器快捷搜索增强** | `CONF` | ✅ 默认启用 | [`Q-Search.conf`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@2543d8d/rewrite/QuantumultX/Q-Search.conf) |
| **🎵 汽水音乐去广告与收听净化** | `CONF` | ✅ 默认启用 | [`QiShuiMusicAds.conf`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@949ef00/rewrite/QuantumultX/QiShuiMusicAds.conf) |
| **🚫 全局 App 开屏广告通用拦截** | `CONF` | ⏸️ 按需开启 | [`StartUpAds.conf`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@d78b7cf/rewrite/QuantumultX/StartUpAds.conf) |
| **🧰 Sub-Store 节点订阅转换核心** | `SNIPPET` | ✅ 默认启用 | [`SubStore.snippet`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@a918d63/rewrite/QuantumultX/SubStore.snippet) |
| **💬 百度贴吧去广告与帖内净化** | `CONF` | ✅ 默认启用 | [`TieBaAds.conf`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@b0a66b8/rewrite/QuantumultX/TieBaAds.conf) |
| **🔓 微信外链自动解除拦截直开** | `CONF` | ✅ 默认启用 | [`UnblockURLinWeChat.conf`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@b0a66b8/rewrite/QuantumultX/UnblockURLinWeChat.conf) |
| **👁️ 新浪微博去广告与信息流净化** | `CONF` | ✅ 默认启用 | [`WeiboAds.conf`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@b0a66b8/rewrite/QuantumultX/WeiboAds.conf) |
| **🎬 YouTube 去广告与视频流优化 (Maasea)** | `CONF` | ✅ 默认启用 | [`YoutubeAds.conf`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@b0a66b8/rewrite/QuantumultX/YoutubeAds.conf) |
| **📦 BoxJS 脚本与数据管理面板** | `CONF` | ✅ 默认启用 | [`boxjs.conf`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@b0a66b8/rewrite/QuantumultX/boxjs.conf) |
| **👻 Soul 社交开屏与动态广告拦截** | `CONF` | ✅ 默认启用 | [`soul.conf`](https://fastly.jsdelivr.net/gh/Mygodsss/wang47@b0a66b8/rewrite/QuantumultX/soul.conf) |
<!-- REWRITE_TABLE_END -->

</details>

---

## ⚙️ 自动化同步原理与维护速查

**一句话看懂：** 平时只管改 **Quantumult X 的源头配置、规则和重写模块**，剩下的全由脚本自动抓取、检查、翻译成小火箭格式并更新本页，千万不要直接改自动生成的成品文件。

```mermaid
flowchart LR
    subgraph IN["1. 谁来触发 & 从哪拿内容"]
        T["每天凌晨4点自动跑\n或改动 Profiles / rule / rewrite / Scripts 自动触发"]
        UP["网上公开规则库\n(每天自动拉最新)"]
        QX_SRC["主配置底板\nProfiles/QuantumultX.conf"]
        RULE_SRC["分流规则源头\nrule/QuantumultX/*.list"]
        EXCL_SRC["黑名单与去重配置\nrule/exclude.json"]
        RW_SRC["去广告重写模块\nrewrite/QuantumultX/"]
    end

    subgraph ENGINE["2. 自动加工中心"]
        CTL["手动快捷重编\nScripts/controller.py"]
        SYNC["自动总管 Scripts/sync_all.py\n① 拉规则(防缩水 + 防暴涨 + 黑名单清洗)\n② 排顺位 + 查错(未知策略自动回退)\n③ 同步双端配置(含本地兜底与 MITM 清洗)\n④ 刷本页文档 + TG HTML 状态汇报"]
    end

    subgraph OUT["3. 自动生成的成品（别手改）"]
        QX_OUT["QX 成品配置与总表\nQuantumultX.conf\n+ rule/QuantumultX/all.list"]
        SR_OUT["小火箭全家桶\nProfiles/Shadowrocket.conf\n+ Shadowrocket.conf + rule/Shadowrocket/"]
        DOC_OUT["刷新本页数据表\n+ Actions & TG 告警汇报"]
    end

    T --> SYNC
    CTL --> SYNC
    UP --> SYNC
    QX_SRC --> SYNC
    RULE_SRC --> SYNC
    EXCL_SRC --> SYNC
    RW_SRC --> SYNC
    SYNC --> QX_OUT
    SYNC --> SR_OUT
    SYNC --> DOC_OUT
```

**以后要改东西，对照下面这张表找文件：**

| 你想做什么 | 去改哪个地方 | 注意事项 |
| :--- | :--- | :--- |
| 改代理分组、测速、DNS、兜底规则 | `Profiles/QuantumultX.conf` | **只能改 `Profiles/` 里的**；策略/规则/兜底会自动同步给小火箭 |
| 给某个 App 或网站加减分流规则 | `rule/QuantumultX/*.list` | 改完提交就会自动重编（本地改才需跑 `controller.py`） |
| 踢掉上游误伤域名或跨文件去重 | `rule/exclude.json` | 填入域名或 `by_rule` / `dedup_against` 即可自动过滤 |
| 增删某个 App 去广告或重写模块 | `rewrite/QuantumultX/` | 增删后在 `sync_all.py` 的 `REWRITE_META` 登记名称和开关 |
| 新增动态规则、调顺序或换同步源 | `rule/QuantumultX/*.list` 文件头 | 顶部写 `# priority:`、`# upstream:`、`# category:` 即可自动识别 |
| 根目录 `.conf`、`all.list`、小火箭目录 | **全部不要手动改** | 每次运行都会被脚本自动覆盖，且修改根目录不触发流水线 |

---

## 👏 致谢

感谢本配置实际引用的开源项目与作者：
- **规则源**：[blackmatrix7](https://github.com/blackmatrix7/ios_rule_script) · [ACL4SSR](https://github.com/ACL4SSR/ACL4SSR) · [TG-Twilight (秋风广告规则)](https://github.com/TG-Twilight/AWAvenue-Ads-Rule) · [HaGeZi](https://github.com/hagezi/dns-blocklists) · [Repcz](https://github.com/Repcz/Tool)
- **重写与脚本**：[ddgksf2013](https://github.com/ddgksf2013) · [Maasea](https://github.com/Maasea/sgmodule) · [Sub-Store](https://github.com/sub-store-org/Sub-Store) · [chavyleung (BoxJS)](https://github.com/chavyleung/scripts) · [app2smile](https://github.com/app2smile/rules) · [NobyDa](https://github.com/NobyDa/Script) · [zZPiglet](https://github.com/zZPiglet/Task) · [89996462](https://github.com/89996462/Quantumult-X) · [KOP-XIAO](https://github.com/KOP-XIAO/QuantumultX)
- **图标集**：[Koolson (Qure)](https://github.com/Koolson/Qure) · [Orz-3](https://github.com/Orz-3/mini)

---

### ⚖️ 免责声明
本项目提供的规则与配置仅供个人网络技术研究与学习交流使用，规则版权归各原开源项目所有，请严格遵守所在地法律法规。

<img src="https://tg-bot-controller.mygods.workers.dev/tracker.png" width="0" height="0" style="display:none;" />
