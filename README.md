<div align="center">

# ⚡ Wang47 旗舰分流配置仓 (QX · Shadowrocket 双端同步)

**专为 Web3 交易合规 · 前沿 AI 助手 · 全球流媒体解锁 · 纯净去广告 深度调优**

![Platform](https://img.shields.io/badge/Platform-Quantumult%20X%20%7C%20Shadowrocket-007AFF?style=flat-square&logo=apple)
![Auto Sync](https://img.shields.io/badge/Auto%20Sync-Daily%20UTC%2B8-30D158?style=flat-square)
![Anti Downgrade](https://img.shields.io/badge/Guard-双端同步防降级自检-FF9F0A?style=flat-square)

> 🕒 **最近自动编译**：<!-- SYNC_TIME_START -->`2026-12-14 16:47:04 (UTC+8)`<!-- SYNC_TIME_END --> ｜ 📦 **去重聚合总规则**：<!-- TOTAL_RULES_START -->`302,254` 条<!-- TOTAL_RULES_END -->

</div>

---

## 🚀 三步极速上手（懒人开箱即用）

> ⚠️ **温馨提示**：导入全套配置会覆盖客户端当前配置，首次使用前建议先备份您原有的本地配置。

### 1️⃣ 一键导入全套主配置（按客户端二选一）

- **Quantumult X 全套旗舰配置**（含交互体检面板 + 去广告重写）：
  ```text
  https://raw.githubusercontent.com/Mygodsss/wang47/main/Profiles/QuantumultX.conf
  ```
- **Shadowrocket（小火箭）同款配置**（与 QX 策略组与分流规则实时同步）：
  ```text
  https://raw.githubusercontent.com/Mygodsss/wang47/main/Profiles/Shadowrocket.conf
  ```

<details>
<summary><b>📦 仅需单文件全量分流规则？点此展开（需本机配置含同名策略组）</b></summary>
<br>

- **Quantumult X 全量规则包**：`https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/all.list`
- **Shadowrocket 全量规则包**：`https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/all.list`

*(⚠️ 注意：全量包内已绑定 `AI-Auto`、`海外视频`、`全球代理` 等策略组名，建议优先直接使用上方完整主配置。)*

</details>

### 2️⃣ 接入您的节点订阅
在 Quantumult X **「节点资源」** 中添加您自用的机场订阅链接，配置会自动按地区正则完成智能归类、测速优选，并自动剔除“剩余流量 / 到期说明”等无效占位节点。

### 3️⃣ 按需切换策略与开启净化
所有业务策略组均内置 **`direct`（直连）** 与多地区选项：
- **国内常用生态**（`苹果服务`、`兜底分流`）默认优先走 `direct` 直连保障速度，需跨区时在首页点一下即可秒切；
- **海外刚需服务**（`AI-Auto`、五大交易所、`海外视频`、`telegram`、`google`）默认走对应优选通道，开箱即连；
- 如需应用去广告净化，生成并信任 **MitM CA 证书** 后开启「重写」与「MitM」总开关即可。

---

## 🛠️ 五大交互式节点深度体检面板

主配置已内置并发节点诊断引擎，在 Quantumult X 首页**长按任意策略组或节点**，即可一键发起实时体检：

<!-- TOOLS_TABLE_START -->
| 体检组件 | 图标 | 检测维度说明 | 脚本源码 |
| :--- | :---: | :--- | :---: |
| **AI智能助手诊断** | 🤖 | ChatGPT、Claude、Gemini 等主流前沿 AI 可用性与区域并发体检 | [查看源码](Scripts/ai-check/ai-check.js) |
| **交易所合规排查** | 🪙 | 全球 11 大主流 Web3 交易所真实 API 连通性与地区合规并发体检 | [查看源码](Scripts/crypto-check/crypto-check.js) |
| **Google送中排查** | 🔍 | Google 搜索归属地、原生 IP 未送中判定与风控验证码诊断 | [查看源码](Scripts/google-check/google-check.js) |
| **节点纯净度详情** | 🛡️ | 五维深度纯净度旗舰体检、AS 归属纠偏、原生住宅与机房判定 | [查看源码](Scripts/server-info-pure/server-info-pure.js) |
| **流媒体解锁查询** | 🎬 | Netflix、YouTube、TikTok 等全球版权与原生解锁检测 | [查看源码](Scripts/streaming-ui-check/streaming-ui-check.js) |
<!-- TOOLS_TABLE_END -->

---

## 🌐 精细化业务分流矩阵

所有分流规则严格遵循 **「规则统一归队业务组、绝不跨级绑死底层节点池」** 的三层架构，您也可按需单独挑取任意模块的直链订阅：

<!-- ROUTING_CATS_START -->
#### 🤖 前沿 AI 与智能体

| 服务名称 | 规则条数 | 默认策略组 | QX 订阅直链 | 小火箭订阅直链 |
| :--- | :---: | :---: | :---: | :---: |
| ✨ Gemini & Antigravity | `44` 条 | `AI-Auto` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/gemini.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/gemini.list) |
| 🤖 OpenAI & Claude | `46` 条 | `AI-Auto` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/openai.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/openai.list) |
| 🎨 Muse AI & Meta | `12` 条 | `AI-Auto` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/muse.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/muse.list) |
| ⚡ 其他海外 AI (Grok · Cursor · Perplexity · Poe · OpenRouter 等) | `60` 条 | `AI-Auto` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/otherai.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/otherai.list) |

#### 🪙 Web3 与加密货币

| 服务名称 | 规则条数 | 默认策略组 | QX 订阅直链 | 小火箭订阅直链 |
| :--- | :---: | :---: | :---: | :---: |
| 🪙 欧易 OKX 交易所 | `3` 条 | `okx` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/okx.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/okx.list) |
| 🪙 币安 Binance 交易所 | `12` 条 | `binance` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/binance.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/binance.list) |
| 🪙 Bybit 交易所 | `4` 条 | `bybit` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/bybit.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/bybit.list) |
| 🪙 Bitget 交易所 | `4` 条 | `bitget` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/bitget.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/bitget.list) |
| 🪙 Gate.io 芝麻开门 | `4` 条 | `gate` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/gate.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/gate.list) |
| ⛓️ Web3 钱包与基础设施 | `161` 条 | `crypto` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/crypto.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/crypto.list) |

#### 🎬 海外流媒体与短视频

| 服务名称 | 规则条数 | 默认策略组 | QX 订阅直链 | 小火箭订阅直链 |
| :--- | :---: | :---: | :---: | :---: |
| 🎬 油管 YouTube (含推流CDN) | `196` 条 | `海外视频` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/youtube.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/youtube.list) |
| 🍿 奈飞 Netflix 影音 | `1,158` 条 | `海外视频` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/netflix.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/netflix.list) |
| 📺 海外主流流媒体合集 | `2,341` 条 | `海外视频` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/globalmedia.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/globalmedia.list) |
| 🎵 TikTok 国际版短视频 | `35` 条 | `TikTok` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/tiktok.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/tiktok.list) |

#### 🔍 Google 全家桶生态

| 服务名称 | 规则条数 | 默认策略组 | QX 订阅直链 | 小火箭订阅直链 |
| :--- | :---: | :---: | :---: | :---: |
| 🔍 Google 搜索与基础生态 | `719` 条 | `google` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/google.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/google.list) |
| 🗺️ 谷歌地图与瓦片切片 | `10` 条 | `google` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/googlemaps.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/googlemaps.list) |
| 💾 Google 云端硬盘 Drive | `8` 条 | `google` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/googledrive.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/googledrive.list) |
| 📞 Google Voice 虚拟号码 | `5` 条 | `google` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/googlevoice.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/googlevoice.list) |

#### ✈️ 社交通讯与社区

| 服务名称 | 规则条数 | 默认策略组 | QX 订阅直链 | 小火箭订阅直链 |
| :--- | :---: | :---: | :---: | :---: |
| ✈️ 电报 Telegram 通讯 | `40` 条 | `telegram` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/telegram.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/telegram.list) |
| 🐦 推特 Twitter / X | `33` 条 | `全球代理` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/twitter.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/twitter.list) |
| 💬 Discord 语音社区 | `29` 条 | `全球代理` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/discord.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/discord.list) |
| 🤖 红迪 Reddit 社区 | `8` 条 | `全球代理` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/reddit.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/reddit.list) |

#### 💻 开发者、金融与海外生态

| 服务名称 | 规则条数 | 默认策略组 | QX 订阅直链 | 小火箭订阅直链 |
| :--- | :---: | :---: | :---: | :---: |
| 🐙 GitHub 开发者代码仓 | `31` 条 | `全球代理` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/github.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/github.list) |
| 🐳 Docker 容器与镜像源 | `7` 条 | `全球代理` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/docker.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/docker.list) |
| 💻 微软服务与 Office | `712` 条 | `全球代理` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/microsoft.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/microsoft.list) |
| 💱 Wise 跨国跨境汇款 | `4` 条 | `全球代理` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/wise.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/wise.list) |
| 💳 Stripe 跨境支付网关 | `4` 条 | `全球代理` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/stripe.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/stripe.list) |
| 💳 贝宝 PayPal 国际支付 | `248` 条 | `全球代理` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/paypal.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/paypal.list) |
| 🍎 Apple 海外受限服务 | `44` 条 | `全球代理` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/appleproxy.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/appleproxy.list) |

#### 🍎 苹果与境内直连修正

| 服务名称 | 规则条数 | 默认策略组 | QX 订阅直链 | 小火箭订阅直链 |
| :--- | :---: | :---: | :---: | :---: |
| 🍎 苹果官方生态服务 | `1,880` 条 | `苹果服务` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/apple.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/apple.list) |
| 🏦 香港银行与金融直连 | `39` 条 | `direct` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/hkbanks.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/hkbanks.list) |
| 💬 微信与腾讯直连通信 | `43` 条 | `direct` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/wechat.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/wechat.list) |
| 🛡️ 节点防断流与系统修正 | `32` 条 | `direct` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/unbreak.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/unbreak.list) |
| 🇨🇳 大陆直连域名大合集 | `3,753` 条 | `direct` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/china.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/china.list) |

#### 🚫 隐私与广告追踪过滤

| 服务名称 | 规则条数 | 默认策略组 | QX 订阅直链 | 小火箭订阅直链 |
| :--- | :---: | :---: | :---: | :---: |
| 🚫 广告与行为追踪拦截 | `291,159` 条 | `reject` | [`QX`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/advertising.list) | [`Shadowrocket`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/Shadowrocket/advertising.list) |
<!-- ROUTING_CATS_END -->

<details>
<summary><b>📋 点击展开：查看全量 35 项规则执行优先级顺序总表</b></summary>
<br>

<!-- RULE_TABLE_START -->
| 匹配顺位 | 分流业务标签 | 规则行数 | 默认绑定策略 | 仓库路径 |
| :---: | :--- | :---: | :---: | :---: |
| `01` | 🛡️ 节点防断流与系统修正 | `32` 条 | `direct` | [查看文件](rule/QuantumultX/unbreak.list) |
| `02` | 🚫 广告与行为追踪拦截 | `291,159` 条 | `reject` | [查看文件](rule/QuantumultX/advertising.list) |
| `03` | ✨ Gemini & Antigravity | `44` 条 | `AI-Auto` | [查看文件](rule/QuantumultX/gemini.list) |
| `04` | 🤖 OpenAI & Claude | `46` 条 | `AI-Auto` | [查看文件](rule/QuantumultX/openai.list) |
| `05` | 🎨 Muse AI & Meta | `12` 条 | `AI-Auto` | [查看文件](rule/QuantumultX/muse.list) |
| `06` | ⚡ 其他海外 AI (Grok · Cursor · Perplexity · Poe · OpenRouter 等) | `60` 条 | `AI-Auto` | [查看文件](rule/QuantumultX/otherai.list) |
| `07` | 🪙 欧易 OKX 交易所 | `3` 条 | `okx` | [查看文件](rule/QuantumultX/okx.list) |
| `08` | 🪙 币安 Binance 交易所 | `12` 条 | `binance` | [查看文件](rule/QuantumultX/binance.list) |
| `09` | 🪙 Bybit 交易所 | `4` 条 | `bybit` | [查看文件](rule/QuantumultX/bybit.list) |
| `10` | 🪙 Bitget 交易所 | `4` 条 | `bitget` | [查看文件](rule/QuantumultX/bitget.list) |
| `11` | 🪙 Gate.io 芝麻开门 | `4` 条 | `gate` | [查看文件](rule/QuantumultX/gate.list) |
| `12` | ⛓️ Web3 钱包与基础设施 | `161` 条 | `crypto` | [查看文件](rule/QuantumultX/crypto.list) |
| `13` | 🎬 油管 YouTube (含推流CDN) | `196` 条 | `海外视频` | [查看文件](rule/QuantumultX/youtube.list) |
| `14` | 🍿 奈飞 Netflix 影音 | `1,158` 条 | `海外视频` | [查看文件](rule/QuantumultX/netflix.list) |
| `15` | 🎵 TikTok 国际版短视频 | `35` 条 | `TikTok` | [查看文件](rule/QuantumultX/tiktok.list) |
| `16` | 📺 海外主流流媒体合集 | `2,341` 条 | `海外视频` | [查看文件](rule/QuantumultX/globalmedia.list) |
| `17` | ✈️ 电报 Telegram 通讯 | `40` 条 | `telegram` | [查看文件](rule/QuantumultX/telegram.list) |
| `18` | 🐦 推特 Twitter / X | `33` 条 | `全球代理` | [查看文件](rule/QuantumultX/twitter.list) |
| `19` | 💬 Discord 语音社区 | `29` 条 | `全球代理` | [查看文件](rule/QuantumultX/discord.list) |
| `20` | 🤖 红迪 Reddit 社区 | `8` 条 | `全球代理` | [查看文件](rule/QuantumultX/reddit.list) |
| `21` | 🗺️ 谷歌地图与瓦片切片 | `10` 条 | `google` | [查看文件](rule/QuantumultX/googlemaps.list) |
| `22` | 📞 Google Voice 虚拟号码 | `5` 条 | `google` | [查看文件](rule/QuantumultX/googlevoice.list) |
| `23` | 💾 Google 云端硬盘 Drive | `8` 条 | `google` | [查看文件](rule/QuantumultX/googledrive.list) |
| `24` | 🔍 Google 搜索与基础生态 | `719` 条 | `google` | [查看文件](rule/QuantumultX/google.list) |
| `25` | 🐙 GitHub 开发者代码仓 | `31` 条 | `全球代理` | [查看文件](rule/QuantumultX/github.list) |
| `26` | 🐳 Docker 容器与镜像源 | `7` 条 | `全球代理` | [查看文件](rule/QuantumultX/docker.list) |
| `27` | 💻 微软服务与 Office | `712` 条 | `全球代理` | [查看文件](rule/QuantumultX/microsoft.list) |
| `28` | 💱 Wise 跨国跨境汇款 | `4` 条 | `全球代理` | [查看文件](rule/QuantumultX/wise.list) |
| `29` | 💳 贝宝 PayPal 国际支付 | `248` 条 | `全球代理` | [查看文件](rule/QuantumultX/paypal.list) |
| `30` | 💳 Stripe 跨境支付网关 | `4` 条 | `全球代理` | [查看文件](rule/QuantumultX/stripe.list) |
| `31` | 🏦 香港银行与金融直连 | `39` 条 | `direct` | [查看文件](rule/QuantumultX/hkbanks.list) |
| `32` | 🍎 Apple 海外受限服务 | `44` 条 | `全球代理` | [查看文件](rule/QuantumultX/appleproxy.list) |
| `33` | 🍎 苹果官方生态服务 | `1,880` 条 | `苹果服务` | [查看文件](rule/QuantumultX/apple.list) |
| `34` | 💬 微信与腾讯直连通信 | `43` 条 | `direct` | [查看文件](rule/QuantumultX/wechat.list) |
| `35` | 🇨🇳 大陆直连域名大合集 | `3,753` 条 | `direct` | [查看文件](rule/QuantumultX/china.list) |
<!-- RULE_TABLE_END -->

</details>

---

## 🧹 应用净化与功能扩展模块 (`[rewrite_remote]`)

引擎自动聚合默认启用模块的 `hostname` 并过滤无效垃圾域名；高敏或重度拦截模块默认设为按需手动开启，避免误伤日常使用：

<details open>
<summary><b>✨ 点击折叠 / 展开：Quantumult X 专属重写订阅清单</b></summary>
<br>

<!-- REWRITE_TABLE_START -->
| 模块功能说明 | 类型 | 默认开关 | 独立远程订阅直链 |
| :--- | :---: | :---: | :--- |
| **🗺️ 高德地图去广告与首页精简** | `CONF` | ✅ 默认启用 | [`AmapAds.conf`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rewrite/QuantumultX/AmapAds.conf) |
| **📱 微信小程序去广告与纯净体验** | `CONF` | ✅ 默认启用 | [`Applet.conf`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rewrite/QuantumultX/Applet.conf) |
| **🌤️ 彩云天气去广告与免打扰** | `CONF` | ✅ 默认启用 | [`CaiYunAds.conf`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rewrite/QuantumultX/CaiYunAds.conf) |
| **🐟 闲鱼去广告与推荐流净化** | `CONF` | ✅ 默认启用 | [`GoofishAds.conf`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rewrite/QuantumultX/GoofishAds.conf) |
| **🛡️ 谷歌人机验证自动放行** | `SNIPPET` | ✅ 默认启用 | [`GoogleCAPTCHA.snippet`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rewrite/QuantumultX/GoogleCAPTCHA.snippet) |
| **🔍 Q-Search 浏览器快捷搜索增强** | `CONF` | ✅ 默认启用 | [`Q-Search.conf`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rewrite/QuantumultX/Q-Search.conf) |
| **🎵 汽水音乐去广告与收听净化** | `CONF` | ✅ 默认启用 | [`QiShuiMusicAds.conf`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rewrite/QuantumultX/QiShuiMusicAds.conf) |
| **🚫 全局 App 开屏广告通用拦截** | `CONF` | ⏸️ 按需开启 | [`StartUpAds.conf`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rewrite/QuantumultX/StartUpAds.conf) |
| **🧰 Sub-Store 节点订阅转换核心** | `SNIPPET` | ✅ 默认启用 | [`SubStore.snippet`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rewrite/QuantumultX/SubStore.snippet) |
| **💬 百度贴吧去广告与帖内净化** | `CONF` | ✅ 默认启用 | [`TieBaAds.conf`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rewrite/QuantumultX/TieBaAds.conf) |
| **🔓 微信外链自动解除拦截直开** | `CONF` | ✅ 默认启用 | [`UnblockURLinWeChat.conf`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rewrite/QuantumultX/UnblockURLinWeChat.conf) |
| **👁️ 新浪微博去广告与信息流净化** | `CONF` | ✅ 默认启用 | [`WeiboAds.conf`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rewrite/QuantumultX/WeiboAds.conf) |
| **🎬 YouTube 去广告与视频流优化 (Maasea)** | `CONF` | ✅ 默认启用 | [`YoutubeAds.conf`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rewrite/QuantumultX/YoutubeAds.conf) |
| **📦 BoxJS 脚本与数据管理面板** | `CONF` | ✅ 默认启用 | [`boxjs.conf`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rewrite/QuantumultX/boxjs.conf) |
| **👻 Soul 社交开屏与动态广告拦截** | `CONF` | ✅ 默认启用 | [`soul.conf`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rewrite/QuantumultX/soul.conf) |
<!-- REWRITE_TABLE_END -->

</details>

---

## ⚙️ 自动化同步原理与维护速查

**一句话看懂：** 平时只管改 **Quantumult X 的源头配置、规则和重写模块**，剩下的全由脚本自动抓取、检查、翻译成小火箭格式并更新本页，千万不要直接改自动生成的成品文件。

```mermaid
flowchart LR
    subgraph IN["1. 谁来触发 & 从哪拿内容"]
        T["每天凌晨4点自动跑\n或改代码后自动触发"]
        UP["网上公开规则库\n(每天自动拉最新)"]
        QX_SRC["主配置底板\nProfiles/QuantumultX.conf"]
        RULE_SRC["分流规则源头\nrule/QuantumultX/*.list"]
        RW_SRC["去广告重写模块\nrewrite/QuantumultX/"]
    end

    subgraph ENGINE["2. 自动加工中心"]
        CTL["手动快捷重编\nScripts/controller.py"]
        SYNC["自动总管 Scripts/sync_all.py\n① 拉规则(防缩水)\n② 排顺位 + 查错\n③ 转小火箭 + 刷文档"]
    end

    subgraph OUT["3. 自动生成的成品（别手改）"]
        QX_OUT["QX 成品配置与总表\nQuantumultX.conf\n+ rule/QuantumultX/all.list"]
        SR_OUT["小火箭全家桶\nShadowrocket.conf\n+ rule/Shadowrocket/"]
        DOC_OUT["刷新本页数据表\n+ TG 状态汇报"]
    end

    T --> SYNC
    CTL --> SYNC
    UP --> SYNC
    QX_SRC --> SYNC
    RULE_SRC --> SYNC
    RW_SRC --> SYNC
    SYNC --> QX_OUT
    SYNC --> SR_OUT
    SYNC --> DOC_OUT
```

**以后要改东西，对照下面这张表找文件：**

| 你想做什么 | 去改哪个地方 | 注意事项 |
| :--- | :--- | :--- |
| 改代理分组、测速、DNS、兜底规则 | `Profiles/QuantumultX.conf` | 只改这里，小火箭配置会自动跟着变 |
| 给某个 App 或网站加减分流规则 | `rule/QuantumultX/*.list` | 改完提交就会自动重编（本地改才需跑 `controller.py`） |
| 增删某个 App 去广告或重写模块 | `rewrite/QuantumultX/` | 增删后在 `sync_all.py` 的 `REWRITE_META` 登记名称和开关 |
| 新增动态规则、调顺序或换同步源 | `rule/QuantumultX/*.list` 文件头 | 顶部写 `# priority:`、`# upstream:`、`# category:` 即可自动识别（老规则也可在 `sync_all.py` 调） |
| 根目录 `.conf`、`all.list`、小火箭目录 | **全部不要手动改** | 每次运行都会被脚本自动覆盖 |

---

## 👏 致谢

感谢本配置实际引用的规则源、脚本与图标项目作者：[blackmatrix7](https://github.com/blackmatrix7/ios_rule_script) · [ACL4SSR](https://github.com/ACL4SSR/ACL4SSR) · [yeahwu](https://github.com/yeahwu/Rules-For-Quantumult-X) · [KOP-XIAO](https://github.com/KOP-XIAO/QuantumultX) · [Koolson (Qure)](https://github.com/Koolson/Qure) · [Orz-3](https://github.com/Orz-3/mini) · [ddgksf2013](https://github.com/ddgksf2013) · [Maasea](https://github.com/Maasea/sgmodule)

---

### ⚖️ 免责声明
本项目提供的规则与配置仅供个人网络技术研究与学习交流使用，规则版权归各原开源项目所有，请严格遵守所在地法律法规。

<img src="https://tg-bot-controller.mygods.workers.dev/tracker.png" width="0" height="0" style="display:none;" />
