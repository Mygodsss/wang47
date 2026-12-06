<div align="center">

# ⚡ Wang47 Quantumult X 旗舰分流配置仓

**专为 Web3 交易合规 · 前沿 AI 助手 · 全球流媒体解锁 · 纯净去广告 深度调优**

![Platform](https://img.shields.io/badge/Platform-Quantumult%20X-007AFF?style=flat-square&logo=apple)
![Auto Sync](https://img.shields.io/badge/Auto%20Sync-Daily%20UTC%2B8-30D158?style=flat-square)
![Anti Downgrade](https://img.shields.io/badge/Guard-防降级熔断自检-FF9F0A?style=flat-square)

> 🕒 **最近自动编译**：<!-- SYNC_TIME_START -->`2026-12-07 01:28:04 (UTC+8)`<!-- SYNC_TIME_END --> ｜ 📦 **去重聚合总规则**：<!-- TOTAL_RULES_START -->`302,214` 条<!-- TOTAL_RULES_END -->

</div>

---

## 🚀 三步极速上手（懒人开箱即用）

> ⚠️ **温馨提示**：导入全套配置会覆盖客户端当前配置，首次使用前建议先备份您原有的本地配置。

### 1️⃣ 一键导入全套旗舰主配置
复制下方配置直链，打开 **Quantumult X** $\rightarrow$ 右下角风车图标 $\rightarrow$ **配置文件「下载」** $\rightarrow$ 粘贴并保存：

```text
https://raw.githubusercontent.com/Mygodsss/wang47/main/Profiles/QuantumultX.conf
```

*(如果您已有自己的配置、只想单独引用分流规则，可在「分流引用」中添加下方全量规则包。⚠️ 注意：该规则包内已绑定 `AI-Auto`、`海外视频`、`全球代理` 等策略组名，您的本机配置里需要有同名策略组才能生效，建议直接搭配上面的主配置使用：)*
```text
https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/all.list
```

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

| 服务名称 | 规则条数 | 默认归属策略组 | 独立订阅直链 |
| :--- | :---: | :---: | :---: |
| ✨ Gemini & Antigravity | `44` 条 | `AI-Auto` | [`gemini.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/gemini.list) |
| 🤖 OpenAI & Claude | `46` 条 | `AI-Auto` | [`openai.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/openai.list) |

#### 🪙 Web3 与加密货币

| 服务名称 | 规则条数 | 默认归属策略组 | 独立订阅直链 |
| :--- | :---: | :---: | :---: |
| 🪙 欧易 OKX 交易所 | `3` 条 | `okx` | [`okx.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/okx.list) |
| 🪙 币安 Binance 交易所 | `12` 条 | `binance` | [`binance.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/binance.list) |
| 🪙 Bybit 交易所 | `4` 条 | `bybit` | [`bybit.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/bybit.list) |
| 🪙 Bitget 交易所 | `4` 条 | `bitget` | [`bitget.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/bitget.list) |
| 🪙 Gate.io 芝麻开门 | `4` 条 | `gate` | [`gate.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/gate.list) |
| ⛓️ Web3 钱包与基础设施 | `161` 条 | `crypto` | [`crypto.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/crypto.list) |

#### 🎬 海外流媒体与短视频

| 服务名称 | 规则条数 | 默认归属策略组 | 独立订阅直链 |
| :--- | :---: | :---: | :---: |
| 🎬 油管 YouTube (含推流CDN) | `196` 条 | `海外视频` | [`youtube.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/youtube.list) |
| 🍿 奈飞 Netflix 影音 | `1,158` 条 | `海外视频` | [`netflix.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/netflix.list) |
| 📺 海外主流流媒体合集 | `2,341` 条 | `海外视频` | [`globalmedia.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/globalmedia.list) |
| 🎵 TikTok 国际版短视频 | `35` 条 | `TikTok` | [`tiktok.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/tiktok.list) |

#### 🔍 Google 全家桶生态

| 服务名称 | 规则条数 | 默认归属策略组 | 独立订阅直链 |
| :--- | :---: | :---: | :---: |
| 🔍 Google 搜索与基础生态 | `719` 条 | `google` | [`google.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/google.list) |
| 🗺️ 谷歌地图与瓦片切片 | `10` 条 | `google` | [`googlemaps.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/googlemaps.list) |
| 💾 Google 云端硬盘 Drive | `8` 条 | `google` | [`googledrive.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/googledrive.list) |
| 📞 Google Voice 虚拟号码 | `5` 条 | `google` | [`googlevoice.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/googlevoice.list) |

#### ✈️ 社交通讯与社区

| 服务名称 | 规则条数 | 默认归属策略组 | 独立订阅直链 |
| :--- | :---: | :---: | :---: |
| ✈️ 电报 Telegram 通讯 | `40` 条 | `telegram` | [`telegram.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/telegram.list) |
| 🐦 推特 Twitter / X | `33` 条 | `全球代理` | [`twitter.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/twitter.list) |
| 💬 Discord 语音社区 | `29` 条 | `全球代理` | [`discord.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/discord.list) |
| 🤖 红迪 Reddit 社区 | `8` 条 | `全球代理` | [`reddit.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/reddit.list) |

#### 💻 开发者、金融与海外生态

| 服务名称 | 规则条数 | 默认归属策略组 | 独立订阅直链 |
| :--- | :---: | :---: | :---: |
| 🐙 GitHub 开发者代码仓 | `31` 条 | `全球代理` | [`github.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/github.list) |
| 🐳 Docker 容器与镜像源 | `7` 条 | `全球代理` | [`docker.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/docker.list) |
| 💻 微软服务与 Office | `712` 条 | `全球代理` | [`microsoft.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/microsoft.list) |
| 💱 Wise 跨国跨境汇款 | `4` 条 | `全球代理` | [`wise.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/wise.list) |
| 💳 Stripe 跨境支付网关 | `4` 条 | `全球代理` | [`stripe.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/stripe.list) |
| 💳 贝宝 PayPal 国际支付 | `248` 条 | `全球代理` | [`paypal.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/paypal.list) |
| 🍎 Apple 海外受限服务 | `44` 条 | `全球代理` | [`appleproxy.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/appleproxy.list) |

#### 🍎 苹果与境内直连修正

| 服务名称 | 规则条数 | 默认归属策略组 | 独立订阅直链 |
| :--- | :---: | :---: | :---: |
| 🍎 苹果官方生态服务 | `1,880` 条 | `苹果服务` | [`apple.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/apple.list) |
| 🏦 香港银行与金融直连 | `39` 条 | `direct` | [`hkbanks.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/hkbanks.list) |
| 💬 微信与腾讯直连通信 | `43` 条 | `direct` | [`wechat.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/wechat.list) |
| 🛡️ 节点防断流与系统修正 | `32` 条 | `direct` | [`unbreak.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/unbreak.list) |
| 🇨🇳 大陆直连域名大合集 | `3,753` 条 | `direct` | [`china.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/china.list) |

#### 🚫 隐私与广告追踪过滤

| 服务名称 | 规则条数 | 默认归属策略组 | 独立订阅直链 |
| :--- | :---: | :---: | :---: |
| 🚫 广告与行为追踪拦截 | `291,159` 条 | `reject` | [`advertising.list`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rule/QuantumultX/advertising.list) |
<!-- ROUTING_CATS_END -->

<details>
<summary><b>📋 点击展开：查看全量 33 项规则执行优先级顺序总表</b></summary>
<br>

<!-- RULE_TABLE_START -->
| 匹配顺位 | 分流业务标签 | 规则行数 | 默认绑定策略 | 仓库路径 |
| :---: | :--- | :---: | :---: | :---: |
| `01` | 🛡️ 节点防断流与系统修正 | `32` 条 | `direct` | [查看文件](rule/QuantumultX/unbreak.list) |
| `02` | 🚫 广告与行为追踪拦截 | `291,159` 条 | `reject` | [查看文件](rule/QuantumultX/advertising.list) |
| `03` | ✨ Gemini & Antigravity | `44` 条 | `AI-Auto` | [查看文件](rule/QuantumultX/gemini.list) |
| `04` | 🤖 OpenAI & Claude | `46` 条 | `AI-Auto` | [查看文件](rule/QuantumultX/openai.list) |
| `05` | 🪙 欧易 OKX 交易所 | `3` 条 | `okx` | [查看文件](rule/QuantumultX/okx.list) |
| `06` | 🪙 币安 Binance 交易所 | `12` 条 | `binance` | [查看文件](rule/QuantumultX/binance.list) |
| `07` | 🪙 Bybit 交易所 | `4` 条 | `bybit` | [查看文件](rule/QuantumultX/bybit.list) |
| `08` | 🪙 Bitget 交易所 | `4` 条 | `bitget` | [查看文件](rule/QuantumultX/bitget.list) |
| `09` | 🪙 Gate.io 芝麻开门 | `4` 条 | `gate` | [查看文件](rule/QuantumultX/gate.list) |
| `10` | ⛓️ Web3 钱包与基础设施 | `161` 条 | `crypto` | [查看文件](rule/QuantumultX/crypto.list) |
| `11` | 🎬 油管 YouTube (含推流CDN) | `196` 条 | `海外视频` | [查看文件](rule/QuantumultX/youtube.list) |
| `12` | 🍿 奈飞 Netflix 影音 | `1,158` 条 | `海外视频` | [查看文件](rule/QuantumultX/netflix.list) |
| `13` | 🎵 TikTok 国际版短视频 | `35` 条 | `TikTok` | [查看文件](rule/QuantumultX/tiktok.list) |
| `14` | 📺 海外主流流媒体合集 | `2,341` 条 | `海外视频` | [查看文件](rule/QuantumultX/globalmedia.list) |
| `15` | ✈️ 电报 Telegram 通讯 | `40` 条 | `telegram` | [查看文件](rule/QuantumultX/telegram.list) |
| `16` | 🐦 推特 Twitter / X | `33` 条 | `全球代理` | [查看文件](rule/QuantumultX/twitter.list) |
| `17` | 💬 Discord 语音社区 | `29` 条 | `全球代理` | [查看文件](rule/QuantumultX/discord.list) |
| `18` | 🤖 红迪 Reddit 社区 | `8` 条 | `全球代理` | [查看文件](rule/QuantumultX/reddit.list) |
| `19` | 🗺️ 谷歌地图与瓦片切片 | `10` 条 | `google` | [查看文件](rule/QuantumultX/googlemaps.list) |
| `20` | 📞 Google Voice 虚拟号码 | `5` 条 | `google` | [查看文件](rule/QuantumultX/googlevoice.list) |
| `21` | 💾 Google 云端硬盘 Drive | `8` 条 | `google` | [查看文件](rule/QuantumultX/googledrive.list) |
| `22` | 🔍 Google 搜索与基础生态 | `719` 条 | `google` | [查看文件](rule/QuantumultX/google.list) |
| `23` | 🐙 GitHub 开发者代码仓 | `31` 条 | `全球代理` | [查看文件](rule/QuantumultX/github.list) |
| `24` | 🐳 Docker 容器与镜像源 | `7` 条 | `全球代理` | [查看文件](rule/QuantumultX/docker.list) |
| `25` | 💻 微软服务与 Office | `712` 条 | `全球代理` | [查看文件](rule/QuantumultX/microsoft.list) |
| `26` | 💱 Wise 跨国跨境汇款 | `4` 条 | `全球代理` | [查看文件](rule/QuantumultX/wise.list) |
| `27` | 💳 贝宝 PayPal 国际支付 | `248` 条 | `全球代理` | [查看文件](rule/QuantumultX/paypal.list) |
| `28` | 💳 Stripe 跨境支付网关 | `4` 条 | `全球代理` | [查看文件](rule/QuantumultX/stripe.list) |
| `29` | 🏦 香港银行与金融直连 | `39` 条 | `direct` | [查看文件](rule/QuantumultX/hkbanks.list) |
| `30` | 🍎 Apple 海外受限服务 | `44` 条 | `全球代理` | [查看文件](rule/QuantumultX/appleproxy.list) |
| `31` | 🍎 苹果官方生态服务 | `1,880` 条 | `苹果服务` | [查看文件](rule/QuantumultX/apple.list) |
| `32` | 💬 微信与腾讯直连通信 | `43` 条 | `direct` | [查看文件](rule/QuantumultX/wechat.list) |
| `33` | 🇨🇳 大陆直连域名大合集 | `3,753` 条 | `direct` | [查看文件](rule/QuantumultX/china.list) |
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
| **📍 虚拟定位与位置信息修正模块** | `CONF` | ⏸️ 按需开启 | [`wloc.conf`](https://raw.githubusercontent.com/Mygodsss/wang47/main/rewrite/QuantumultX/wloc.conf) |
<!-- REWRITE_TABLE_END -->

</details>

---

## 👏 致谢

感谢本配置实际引用的规则源、脚本与图标项目作者：[blackmatrix7](https://github.com/blackmatrix7/ios_rule_script) · [ACL4SSR](https://github.com/ACL4SSR/ACL4SSR) · [yeahwu](https://github.com/yeahwu/Rules-For-Quantumult-X) · [KOP-XIAO](https://github.com/KOP-XIAO/QuantumultX) · [Koolson (Qure)](https://github.com/Koolson/Qure) · [Orz-3](https://github.com/Orz-3/mini) · [ddgksf2013](https://github.com/ddgksf2013) · [Maasea](https://github.com/Maasea/sgmodule)

---

### ⚖️ 免责声明
本项目提供的规则与配置仅供个人网络技术研究与学习交流使用，规则版权归各原开源项目所有，请严格遵守所在地法律法规。

<img src="https://tg-bot-controller.mygods.workers.dev/tracker.png" width="0" height="0" style="display:none;" />
