#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Wang47 Quantumult X 全动态规则编译与自检交付引擎 (Pro 旗舰精简升级版)
核心保障：
1. 多线程并发极速抓取 + 指数退避重试 + 行数防降级熔断保护 (Anti-Downgrade Guard)
2. 精品 AI 规则库本地锁定保护 (Gemini+Antigravity / OpenAI+Claude 绝不被外部停更旧库降级)
3. 黄金三层收编架构：所有规则统一归队至业务主控策略组，零跨级乱绑
4. 全量集成包 all.list 标准三段式转译与按优先级全局去重 + 交付前强校验
"""

import hashlib
import json
import os
import re
import shutil
import subprocess
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone, timedelta

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(REPO_ROOT)

HTTP_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
}

VALID_RULE_TYPES = {
    "HOST", "HOST-SUFFIX", "HOST-KEYWORD", "HOST-WILDCARD",
    "IP-CIDR", "IP-CIDR6", "IP6-CIDR", "IP-ASN", "GEOIP", "USER-AGENT"
}

TYPE_NORMALIZE = {
    "DOMAIN": "HOST",
    "DOMAIN-SUFFIX": "HOST-SUFFIX",
    "DOMAIN-KEYWORD": "HOST-KEYWORD",
    "HOST_SUFFIX": "HOST-SUFFIX",
    "HOST_KEYWORD": "HOST-KEYWORD",
    "IP-CIDR6": "IP6-CIDR",
    "IP6-CIDR": "IP6-CIDR",
}


def fetch_data(url, timeout=15, retries=3):
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HTTP_HEADERS)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                if resp.status == 200:
                    return resp.read().decode("utf-8", errors="ignore")
        except Exception:
            if attempt < retries - 1:
                time.sleep(1.0 * (attempt + 1))
    return None


def write_file(path, content):
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def write_if_substantive_changed(path, new_content, normalize_fn=None):
    """仅当实质内容发生变更（忽略动态时间戳/缓存版本号）时才写入，避免产生空提交"""
    normalized_new = new_content.rstrip() + "\n"
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                old_content = f.read()
            cmp_old = normalize_fn(old_content) if normalize_fn else old_content
            cmp_new = normalize_fn(normalized_new) if normalize_fn else normalized_new
            if cmp_old == cmp_new:
                return False
        except Exception:
            pass
    write_file(path, normalized_new)
    return True


def _strip_update_time(text):
    return re.sub(r"^# 更新时间:.*$", "# 更新时间: <TIMESTAMP>", text, flags=re.M)


def _strip_qx_dynamic_tokens(text):
    return re.sub(r"^# Wang47 Quantumult X 动态配置.*$", "# Wang47 Quantumult X 动态配置", text, flags=re.M)


def _strip_sr_dynamic_tokens(text):
    return re.sub(r"^# Wang47 Shadowrocket 动态配置.*$", "# Wang47 Shadowrocket 动态配置", text, flags=re.M)


def _strip_readme_sync_time(text):
    return re.sub(r"(<!-- SYNC_TIME_START -->).*?(<!-- SYNC_TIME_END -->)", r"\g<1><TIMESTAMP>\g<2>", text)


def normalize_rule_line(raw_line):
    """提取并标准化单行规则 -> (rtype, target, has_no_resolve, explicit_policy_or_none)"""
    line = raw_line.strip()
    if not line or line.startswith(("#", ";", "//")):
        return None
    parts = [p.strip() for p in line.split(",") if p.strip()]
    if len(parts) < 2:
        return None
    raw_type = parts[0].upper()
    rtype = TYPE_NORMALIZE.get(raw_type, raw_type)
    if rtype not in VALID_RULE_TYPES:
        return None
    target = parts[1]
    if not target or any(ch.isspace() for ch in target):
        return None
    lower_rest = [p.lower() for p in parts[2:]]
    has_no_resolve = "no-resolve" in lower_rest
    explicit_pol = None
    for p in parts[2:]:
        if p.lower() != "no-resolve":
            explicit_pol = p
            break
    return rtype, target, has_no_resolve, explicit_pol


def count_valid_rules(text):
    if not text:
        return 0
    return sum(1 for l in text.splitlines() if normalize_rule_line(l) is not None)


def safe_update_rule_file(path, new_content, min_ratio=0.5, max_ratio=3.0, min_surge_delta=500, old_baseline_cnt=None):
    """防降级与防暴涨写入保护：禁止空数据覆盖，禁止上游异常缩水(>50%)或异常暴涨(>300%且增量>500)。
    返回状态: 'updated' | 'unchanged' | 'blocked' | 'surge_blocked' | 'empty'
    """
    new_cnt = count_valid_rules(new_content)
    if new_cnt == 0:
        return "empty"
    normalized_new = new_content.rstrip() + "\n"
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                old_content = f.read()
            if old_content == normalized_new:
                return "unchanged"
            old_cnt = old_baseline_cnt if old_baseline_cnt is not None else count_valid_rules(old_content)
            if old_cnt >= 10 and new_cnt < int(old_cnt * min_ratio):
                print(f"⚠️ [防降级拦截] {path} 上游条数异常缩水 ({old_cnt} -> {new_cnt})，已保留本地高质量版本！")
                return "blocked"
            if old_cnt >= 10 and new_cnt > int(old_cnt * max_ratio) and (new_cnt - old_cnt) > min_surge_delta:
                print(f"🚨 [防暴涨拦截] {path} 上游条数异常暴涨 ({old_cnt} -> {new_cnt})，疑似上游污染，已保留本地版本！")
                return "surge_blocked"
        except Exception:
            pass
    write_file(path, normalized_new)
    return "updated"


def extract_header_meta(file_path):
    """解析规则文件顶部元数据注释：tag / policy / priority / upstream / category"""
    meta = {}
    if not file_path or not os.path.exists(file_path):
        return meta
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            for _ in range(40):
                line = f.readline()
                if not line:
                    break
                line = line.strip()
                if line and not line.startswith(("#", ";", "//")):
                    break
                if line.startswith(("#", ";")):
                    m_tag = re.search(r"(?:tag|标签)\s*[:=]\s*(.+)", line, re.IGNORECASE)
                    if m_tag and "tag" not in meta:
                        meta["tag"] = m_tag.group(1).strip()
                    m_pol = re.search(r"(?:policy|策略)\s*[:=]\s*(.+)", line, re.IGNORECASE)
                    if m_pol and "policy" not in meta:
                        meta["policy"] = m_pol.group(1).strip()
                    m_prio = re.search(r"(?:priority|顺位|优先级)\s*[:=]\s*(\d+)", line, re.IGNORECASE)
                    if m_prio and "priority" not in meta:
                        meta["priority"] = int(m_prio.group(1))
                    m_up = re.search(r"(?:upstream|上游|source)\s*[:=]\s*(\S+)", line, re.IGNORECASE)
                    if m_up and "upstream" not in meta:
                        meta["upstream"] = m_up.group(1).strip()
                    m_cat = re.search(r"(?:category|分类)\s*[:=]\s*(.+)", line, re.IGNORECASE)
                    if m_cat and "category" not in meta:
                        meta["category"] = m_cat.group(1).strip()
    except Exception:
        pass
    return meta


HEADER_META_KEY_RE = re.compile(
    r"^[#;]\s*(?:tag|标签|policy|策略|priority|顺位|优先级|upstream|上游|source|category|分类)\s*[:=]",
    re.IGNORECASE
)


def preserve_header_meta(file_path, new_content):
    """上游拉取覆盖时，自动保留原文件顶部的元数据注释"""
    if not file_path or not os.path.exists(file_path) or not new_content:
        return new_content
    saved_headers = []
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            for _ in range(40):
                line = f.readline()
                if not line:
                    break
                s = line.strip()
                if s and not s.startswith(("#", ";", "//")):
                    break
                if HEADER_META_KEY_RE.match(s):
                    saved_headers.append(s)
    except Exception:
        return new_content

    if not saved_headers:
        return new_content

    body_lines = new_content.splitlines()
    filtered_body = []
    for idx, line in enumerate(body_lines):
        if idx < 40 and HEADER_META_KEY_RE.match(line.strip()):
            continue
        filtered_body.append(line)
    while filtered_body and not filtered_body[0].strip():
        filtered_body.pop(0)
    return "\n".join(saved_headers + [""] + filtered_body) + "\n"


PLAIN_DOMAIN_RE = re.compile(
    r"^(?:\*\.)?\.?([a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?(?:\.[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)+)$"
)


def normalize_dynamic_upstream_content(raw_text, stem, default_policy=None):
    """若动态上游规则使用 Surge/Clash 的 DOMAIN* 语法或纯域名列表，自动转译为 QX 标准格式"""
    if not raw_text:
        return raw_text
    lines = raw_text.splitlines()
    pol_default = default_policy or stem
    has_non_qx = any(
        l.strip().upper().startswith(("DOMAIN,", "DOMAIN-SUFFIX,", "DOMAIN-KEYWORD,", "IP-CIDR6,"))
        for l in lines
    )
    if has_non_qx:
        out = []
        for line in lines:
            s = line.strip()
            if not s or s.startswith(("#", ";", "//")):
                out.append(line)
                continue
            parsed = normalize_rule_line(s)
            if not parsed:
                continue
            rtype, target, has_no_resolve, explicit_pol = parsed
            pol = explicit_pol or pol_default
            if rtype in ("IP-CIDR", "IP6-CIDR") and has_no_resolve:
                out.append(f"{rtype},{target},{pol},no-resolve")
            else:
                out.append(f"{rtype},{target},{pol}")
        return "\n".join(out) + "\n"

    if count_valid_rules(raw_text) == 0:
        out = []
        converted = 0
        for line in lines:
            s = line.strip()
            if not s or s.startswith(("#", ";", "//")):
                out.append(line)
                continue
            if "," in s:
                continue
            m = PLAIN_DOMAIN_RE.match(s)
            if m:
                out.append(f"HOST-SUFFIX,{m.group(1)},{pol_default}")
                converted += 1
        if converted > 0:
            return "\n".join(out) + "\n"

    return raw_text


RULES_MAP = {
    "🤖 前沿 AI 与智能体": ["Gemini", "OpenAI", "Muse", "OtherAI"],
    "🪙 Web3 与加密货币": ["OKX", "Binance", "Bybit", "Bitget", "Gate", "Crypto"],
    "🎬 海外流媒体与短视频": ["YouTube", "Netflix", "GlobalMedia", "TikTok"],
    "🔍 Google 全家桶生态": ["Translate", "Google", "GoogleMaps", "GoogleDrive", "GoogleVoice"],
    "✈️ 社交通讯与社区": ["Telegram", "Twitter", "Discord", "Reddit"],
    "💻 开发者、金融与海外生态": ["GitHub", "Docker", "Microsoft", "Wise", "Stripe", "PayPal", "AppleProxy"],
    "🍎 苹果与境内直连修正": ["Apple", "HKBanks", "WeChat", "Unbreak", "China"],
    "🚫 隐私与广告追踪过滤": ["Advertising", "Privacy"]
}

# 所有规则已全面升级为文件头 # upstream: 动态驱动（不再硬编码已归档的 blackmatrix7）
UPSTREAM_SYNC_TARGETS = []

# 已清除退役的冗余文件名黑名单（防止误残留）
DEPRECATED_RULES = {"claude", "spotify", "disney", "appletv", "custom", "coinbase", "kraken"}

NAME_ALIAS = {
    "googlevoice": "GoogleVoice", "googledrive": "GoogleDrive",
    "googlemaps": "GoogleEarth", "gate": "GateIO",
    "appleproxy": "AppleProxy", "apple": "Apple",
    "tiktok": "TikTok", "globalmedia": "GlobalMedia", "wechat": "WeChat", "china": "China",
    "youtube": "YouTube", "github": "GitHub", "paypal": "PayPal", "okx": "OKX"
}

RULE_META = {
    "gemini": ("✨ Gemini & Antigravity", "AI-Auto", 10),
    "openai": ("🤖 OpenAI & Claude", "AI-Auto", 11),
    "muse": ("🎨 Muse AI & Meta", "AI-Auto", 12),
    "unbreak": ("🛡️ 节点防断流与系统修正", "direct", 14),
    "advertising": ("🚫 广告与行为追踪拦截 (秋风轻量)", "reject", 15),
    "privacy": ("🛡️ 苹果原生隐私与遥测拦截 (HaGeZi)", "reject", 16),
    "okx": ("🪙 欧易 OKX 交易所", "okx", 20),
    "binance": ("🪙 币安 Binance 交易所", "binance", 21),
    "bybit": ("🪙 Bybit 交易所", "bybit", 22),
    "bitget": ("🪙 Bitget 交易所", "bitget", 23),
    "gate": ("🪙 Gate.io 芝麻开门", "gate", 24),
    "crypto": ("⛓️ Web3 钱包与基础设施", "crypto", 25),
    "youtube": ("🎬 油管 YouTube (含推流CDN)", "海外视频", 30),
    "netflix": ("🍿 奈飞 Netflix 影音", "海外视频", 31),
    "tiktok": ("🎵 TikTok 国际版短视频", "TikTok", 35),
    "globalmedia": ("📺 海外主流流媒体合集", "海外视频", 36),
    "telegram": ("✈️ 电报 Telegram 通讯", "telegram", 40),
    "twitter": ("🐦 推特 Twitter / X", "AI-Auto", 41),
    "discord": ("💬 Discord 语音社区", "全球代理", 42),
    "reddit": ("🤖 红迪 Reddit 社区", "全球代理", 43),
    "googlemaps": ("🗺️ 谷歌地图与瓦片切片", "google", 50),
    "googlevoice": ("📞 Google Voice 虚拟号码", "google", 51),
    "googledrive": ("💾 Google 云端硬盘 Drive", "google", 52),
    "google": ("🔍 Google 搜索与基础生态", "google", 53),
    "github": ("🐙 GitHub 与开源 CDN", "AI-Auto", 60),
    "docker": ("🐳 Docker 容器与镜像源", "全球代理", 61),
    "microsoft": ("💻 微软服务与 Office", "全球代理", 62),
    "wise": ("💱 Wise 跨国跨境汇款", "全球代理", 63),
    "paypal": ("💳 贝宝 PayPal 国际支付", "AI-Auto", 64),
    "stripe": ("💳 Stripe 跨境支付网关", "全球代理", 65),
    "hkbanks": ("🏦 香港银行与金融直连", "direct", 66),
    "appleproxy": ("🍎 Apple 海外受限服务", "全球代理", 78),
    "apple": ("🍎 苹果官方生态服务", "苹果服务", 80),
    "wechat": ("💬 微信与腾讯直连通信", "direct", 90),
    "china": ("🇨🇳 大陆直连域名大合集", "direct", 100),
}

REWRITE_META = {
    "youtubeads": ("🎬 YouTube 去广告与视频流优化 (Maasea)", True),
    "boxjs": ("📦 BoxJS 脚本与数据管理面板", True),
    "substore": ("🧰 Sub-Store 节点订阅转换核心", True),
    "q-search": ("🔍 Q-Search 浏览器快捷搜索增强", True),
    "googlecaptcha": ("🛡️ 谷歌人机验证自动放行", False),
    "unblockurlinwechat": ("🔓 微信外链自动解除拦截直开", True),
    "applet": ("📱 微信小程序去广告与纯净体验", True),
    "weiboads": ("👁️ 新浪微博去广告与信息流净化", True),
    "tiebaads": ("💬 百度贴吧去广告与帖内净化", True),
    "goofishads": ("🐟 闲鱼去广告与推荐流净化", True),
    "amapads": ("🗺️ 高德地图去广告与首页精简", True),
    "caiyunads": ("🌤️ 彩云天气去广告与免打扰", True),
    "qishuimusicads": ("🎵 汽水音乐去广告与收听净化", True),
    "soul": ("👻 Soul 社交开屏与动态广告拦截", True),
    "startupads": ("🚫 全局 App 开屏广告通用拦截", False),
}


def get_rule_meta(rule_stem, file_path=None):
    key = rule_stem.lower()
    if file_path is None:
        candidate = os.path.join("rule", "QuantumultX", f"{rule_stem}.list")
        if os.path.exists(candidate):
            file_path = candidate
    hmeta = extract_header_meta(file_path) if file_path else {}
    base_tag, base_pol, base_prio = RULE_META.get(
        key, (f"🌐 {rule_stem}", "全球代理", 999)
    )
    return (
        hmeta.get("tag", base_tag),
        hmeta.get("policy", base_pol),
        hmeta.get("priority", base_prio),
    )


def resolve_rule_policy(stem, file_path, defined_policies, warnings_list=None):
    """统一校验规则绑定策略：未定义策略在双端配置、全量表、README 中一致回退至 '全球代理' 并输出告警"""
    policy_lookup = {p.lower(): p for p in defined_policies}
    header_meta = extract_header_meta(file_path) if file_path else {}
    _, meta_pol, _ = get_rule_meta(stem, file_path)
    raw_pol = (header_meta.get("policy") or meta_pol or "全球代理").strip()
    if raw_pol in defined_policies:
        return raw_pol
    if raw_pol.lower() in policy_lookup:
        return policy_lookup[raw_pol.lower()]
    fallback = "全球代理" if "全球代理" in defined_policies else ("proxy" if "proxy" in defined_policies else "direct")
    msg = f"{stem}.list 声明了未定义策略 '{raw_pol}'，已统一回退至 '{fallback}'"
    print(f"⚠️ [策略回退告警] {msg}")
    if warnings_list is not None and msg not in warnings_list:
        warnings_list.append(msg)
    return fallback


def load_exclude_config(exclude_path="rule/exclude.json"):
    """读取独立黑名单与跨文件去重配置"""
    if not os.path.exists(exclude_path):
        return {"global": [], "by_rule": {}, "dedup_against": {}}
    try:
        with open(exclude_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return {
            "global": data.get("global", []) or [],
            "by_rule": {k.lower(): v for k, v in (data.get("by_rule") or {}).items()},
            "dedup_against": {k.lower(): v for k, v in (data.get("dedup_against") or {}).items()},
        }
    except Exception as e:
        print(f"⚠️ [黑名单配置读取失败] {exclude_path}: {e}")
        return {"global": [], "by_rule": {}, "dedup_against": {}}


def apply_exclude_rules(raw_text, stem, qx_rule_dir="rule/QuantumultX", exclude_path="rule/exclude.json"):
    """按独立黑名单与前序规则重叠表清洗规则行，保留注释与文件头元数据"""
    if not raw_text:
        return raw_text, 0
    cfg = load_exclude_config(exclude_path)
    key = stem.lower()
    raw_excludes = list(cfg["global"]) + list(cfg["by_rule"].get(key, []))
    against_stems = cfg["dedup_against"].get(key, [])

    exact_pairs = set()
    bare_targets = set()
    for item in raw_excludes:
        s = str(item).strip()
        if not s:
            continue
        if "," in s:
            parts = [p.strip() for p in s.split(",")]
            if len(parts) >= 2:
                rt = TYPE_NORMALIZE.get(parts[0].upper(), parts[0].upper())
                exact_pairs.add((rt, parts[1].lower()))
        else:
            bare_targets.add(s.lower())

    ref_exact = set()
    ref_suffixes = set()
    for ref_stem in against_stems:
        ref_fp = os.path.join(qx_rule_dir, f"{ref_stem}.list")
        if not os.path.exists(ref_fp):
            continue
        with open(ref_fp, "r", encoding="utf-8", errors="ignore") as rf:
            for rl in rf:
                parsed = normalize_rule_line(rl)
                if not parsed:
                    continue
                rt, tgt, _, _ = parsed
                tlow = tgt.lower()
                ref_exact.add((rt, tlow))
                if rt == "HOST-SUFFIX":
                    ref_suffixes.add(tlow)

    out = []
    removed = 0
    for line in raw_text.splitlines():
        parsed = normalize_rule_line(line)
        if not parsed:
            out.append(line)
            continue
        rt, tgt, _, _ = parsed
        tlow = tgt.lower()
        is_excluded = (
            tlow in bare_targets
            or (rt, tlow) in exact_pairs
            or (rt, tlow) in ref_exact
            or (rt in ("HOST", "HOST-SUFFIX") and any(tlow == sd or tlow.endswith("." + sd) for sd in ref_suffixes))
        )
        if is_excluded:
            removed += 1
            continue
        out.append(line)

    if removed > 0:
        out = [
            re.sub(r"^(#\s*规则统计:\s*)\d+", lambda m: f"{m.group(1)}{count_valid_rules(chr(10).join(out))}", l)
            if l.strip().startswith("# 规则统计:") else l
            for l in out
        ]
    return "\n".join(out) + ("\n" if raw_text.endswith("\n") or out else ""), removed


def parse_defined_qx_policies(conf_path="Profiles/QuantumultX.conf"):
    policies = {"direct", "reject", "proxy"}
    if not os.path.exists(conf_path):
        return policies
    with open(conf_path, "r", encoding="utf-8", errors="ignore") as f:
        text = f.read()
    for m in re.finditer(r"^(?:static|url-latency-benchmark|available|round-robin)\s*=\s*([^,\s]+)", text, re.M):
        policies.add(m.group(1).strip())
    return policies


def scan_detection_scripts(scripts_dir="Scripts"):
    """纯动态扫描 Scripts 目录，增删检测组件自动实时感知并提取纯净描述"""
    if not os.path.exists(scripts_dir):
        return []

    DEFAULT_META = {
        "server-info-pure": ("节点纯净度详情", "🛡️", "五维深度纯净度旗舰体检、AS 归属纠偏、原生住宅与机房判定"),
        "streaming-ui-check": ("流媒体解锁查询", "🎬", "Netflix、YouTube、TikTok 等全球版权与原生解锁检测"),
        "ai-check": ("AI智能助手诊断", "🤖", "ChatGPT、Claude、Gemini、Muse 等主流前沿 AI 可用性与区域并发体检"),
        "google-check": ("Google送中排查", "🔍", "Google 搜索归属地、原生 IP 未送中判定与风控验证码诊断"),
        "crypto-check": ("交易所合规排查", "🪙", "全球 11 大主流 Web3 交易所真实 API 连通性与地区合规并发体检")
    }

    scanned = []
    for item in sorted(os.listdir(scripts_dir)):
        dir_path = os.path.join(scripts_dir, item)
        if not os.path.isdir(dir_path):
            continue
        js_file = os.path.join(dir_path, f"{item}.js")
        if not os.path.exists(js_file):
            continue

        if item in DEFAULT_META:
            tag, icon, desc = DEFAULT_META[item]
        else:
            tag = f"🔧 {item}"
            icon = "⚡"
            desc = "自定义节点交互诊断组件"
            try:
                with open(js_file, "r", encoding="utf-8", errors="ignore") as f:
                    c = f.read(600)
                    m = re.search(r"/\*\*([\s\S]*?)\*/", c)
                    if m:
                        lines = [
                            l.strip().lstrip("*").strip()
                            for l in m.group(1).splitlines()
                            if l.strip().lstrip("*").strip()
                        ]
                        if lines and not lines[0].lower().startswith("thanks to"):
                            desc = lines[0]
            except Exception:
                pass

        png_name = f"{item}.png" if os.path.exists(os.path.join(dir_path, f"{item}.png")) else "icon.png"
        with open(js_file, "rb") as jf:
            js_hash = hashlib.sha256(jf.read()).hexdigest()[:8]
        scanned.append({
            "name": item,
            "tag": tag,
            "icon": icon,
            "desc": desc,
            "js_hash": js_hash,
            "js_rel": f"Scripts/{item}/{item}.js",
            "png_rel": f"Scripts/{item}/{png_name}"
        })
    return scanned


def enhance_google_rules(raw_text):
    """为 Google 基础规则补齐 .google / .goog 新顶级域，并为所有 IP-CIDR 强制附加 no-resolve 防本地 DNS 阻塞"""
    if not raw_text:
        return raw_text
    lines = raw_text.splitlines()
    out = []
    existing_lower = raw_text.lower()
    extra_domains = [
        "HOST-SUFFIX,google,Google",
        "HOST-SUFFIX,goog,Google",
        "HOST-SUFFIX,google.dev,Google",
        "HOST-SUFFIX,1e100.net,Google",
        "HOST-SUFFIX,gvt0.com,Google",
        "HOST-SUFFIX,gvt1.com,Google",
        "HOST-SUFFIX,gvt2.com,Google",
        "HOST-SUFFIX,gvt3.com,Google",
    ]
    extra_cidrs = [
        "IP-CIDR,8.8.8.8/32,Google,no-resolve",
        "IP-CIDR,8.8.4.4/32,Google,no-resolve",
        "IP-CIDR,142.250.0.0/15,Google,no-resolve",
        "IP-CIDR,172.217.0.0/16,Google,no-resolve",
        "IP-CIDR,216.58.192.0/19,Google,no-resolve",
    ]

    for line in lines:
        s = line.strip()
        if s and not s.startswith(("#", ";")):
            parts = [p.strip() for p in s.split(",")]
            if len(parts) >= 2 and parts[0].upper() in ("IP-CIDR", "IP-CIDR6", "IP6-CIDR"):
                rtype = "IP6-CIDR" if parts[0].upper() in ("IP-CIDR6", "IP6-CIDR") else "IP-CIDR"
                pol = parts[2] if len(parts) >= 3 and parts[2].lower() != "no-resolve" else "Google"
                out.append(f"{rtype},{parts[1]},{pol},no-resolve")
                continue
        out.append(line)

    for ed in extra_domains:
        key = ed.split(",")[1].lower()
        if f",{key}," not in existing_lower and f",{key}\n" not in existing_lower:
            out.append(ed)
    for ec in extra_cidrs:
        cidr = ec.split(",")[1]
        if cidr not in existing_lower:
            out.append(ec)

    return "\n".join(out) + "\n"


def build_all_list(qx_rule_dir="rule/QuantumultX", conf_path="Profiles/QuantumultX.conf", policy_warnings=None):
    """编译标准三段式 Quantumult X 全量懒人规则包 all.list（含优先级排序与全局去重）"""
    if not os.path.exists(qx_rule_dir):
        return 0, False
    defined_policies = parse_defined_qx_policies(conf_path)

    all_stems = [
        f[:-5] for f in os.listdir(qx_rule_dir)
        if f.endswith(".list") and f.lower() != "all.list" and f[:-5].lower() not in DEPRECATED_RULES
    ]
    sorted_stems = sorted(all_stems, key=lambda s: (get_rule_meta(s)[2], s.lower()))

    tz = timezone(timedelta(hours=8))
    now_str = datetime.now(tz).strftime("%Y-%m-%d %H:%M:%S")
    qx_master = [
        "# Quantumult X 全量自动化集成规则表 (Pro 防冲突去重版)",
        f"# 更新时间: {now_str} (UTC+8)",
        ""
    ]

    seen_rules = set()
    total_valid = 0

    for stem in sorted_stems:
        qx_path = os.path.join(qx_rule_dir, f"{stem}.list")
        file_policy = resolve_rule_policy(stem, qx_path, defined_policies, policy_warnings)

        with open(qx_path, "r", encoding="utf-8", errors="ignore") as f:
            for raw_line in f:
                parsed = normalize_rule_line(raw_line)
                if not parsed:
                    continue
                rtype, target, has_no_resolve, _ = parsed
                dedup_key = (rtype, target.lower())
                if dedup_key in seen_rules:
                    continue
                seen_rules.add(dedup_key)

                if rtype in ("IP-CIDR", "IP-CIDR6", "IP6-CIDR") and has_no_resolve:
                    qx_master.append(f"{rtype},{target},{file_policy},no-resolve")
                else:
                    qx_master.append(f"{rtype},{target},{file_policy}")
                total_valid += 1

    changed = write_if_substantive_changed(
        os.path.join(qx_rule_dir, "all.list"),
        "\n".join(qx_master) + "\n",
        normalize_fn=_strip_update_time
    )
    return total_valid, changed


def _fetch_single_target(name):
    fname = name.lower()
    up_name = NAME_ALIAS.get(fname, name)
    candidates = [up_name, up_name.lower(), up_name.capitalize()]
    if fname == "appleproxy":
        candidates.extend(["AppleProxy", "apple-proxy", "Apple-Proxy", "Apple/AppleProxy"])

    qx_content = None
    for cand in dict.fromkeys(candidates):
        qx_url = f"https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/rule/QuantumultX/{cand}/{cand}.list"
        qx_content = fetch_data(qx_url)
        if qx_content and count_valid_rules(qx_content) > 0:
            break

    if fname == "google" and qx_content:
        qx_content = enhance_google_rules(qx_content)
    elif fname == "googlevoice":
        gv_extra = [
            "HOST,voice.google.com,GoogleVoice",
            "HOST,voice.telephony.goog,GoogleVoice",
            "HOST-SUFFIX,voice.google.com,GoogleVoice",
            "HOST-KEYWORD,voice.telephony,GoogleVoice"
        ]
        if qx_content:
            existing_lower = qx_content.lower()
            missing_gv = [r for r in gv_extra if r.split(",")[1].lower() not in existing_lower]
            if missing_gv:
                qx_content = qx_content.rstrip() + "\n" + "\n".join(missing_gv) + "\n"
        elif not os.path.exists(f"rule/QuantumultX/{fname}.list"):
            qx_content = "\n".join(gv_extra)
    elif fname == "stripe":
        st_extra = [
            "HOST-SUFFIX,stripe.com,Stripe",
            "HOST-SUFFIX,stripe.network,Stripe",
            "HOST-SUFFIX,stripecdn.com,Stripe",
            "HOST-KEYWORD,stripe,Stripe"
        ]
        if qx_content:
            existing_lower = qx_content.lower()
            missing_st = [r for r in st_extra if r.split(",")[1].lower() not in existing_lower]
            if missing_st:
                qx_content = qx_content.rstrip() + "\n" + "\n".join(missing_st) + "\n"
        elif not os.path.exists(f"rule/QuantumultX/{fname}.list"):
            qx_content = "\n".join(st_extra)
    elif not qx_content and not os.path.exists(f"rule/QuantumultX/{fname}.list"):
        fallbacks = {
            "wise": "HOST-SUFFIX,wise.com\nHOST-SUFFIX,transferwise.com\nHOST-SUFFIX,wise-pay.com\nHOST-KEYWORD,wise-cdn",
            "bybit": "HOST-SUFFIX,bybit.com\nHOST-SUFFIX,bybit-global.com\nHOST-SUFFIX,bytick.com\nHOST-KEYWORD,bybit",
            "bitget": "HOST-SUFFIX,bitget.com\nHOST-SUFFIX,bitget.site\nHOST-SUFFIX,bgstatic.com\nHOST-KEYWORD,bitget",
            "gate": "HOST-SUFFIX,gate.io\nHOST-SUFFIX,gateimg.com\nHOST-SUFFIX,gateio.services\nHOST-KEYWORD,gateio"
        }
        qx_content = fallbacks.get(fname)

    return fname, qx_content


def _fetch_dynamic_upstream(stem, url, fp):
    raw = fetch_data(url)
    if not raw:
        return stem, fp, None, None
    default_policy = extract_header_meta(fp).get("policy")
    normalized = normalize_dynamic_upstream_content(raw, stem, default_policy=default_policy)
    if count_valid_rules(normalized) == 0:
        return stem, fp, None, None
    if stem.lower() == "google":
        normalized = enhance_google_rules(normalized)
    normalized, removed = apply_exclude_rules(normalized, stem)
    if removed:
        print(f"🧹 [黑名单清洗] {stem}.list 已过滤 {removed} 条排除/重叠规则")
    merged = preserve_header_meta(fp, normalized)
    baseline_cnt = None
    if removed and os.path.exists(fp):
        with open(fp, "r", encoding="utf-8", errors="ignore") as ef:
            old_cleaned, _ = apply_exclude_rules(ef.read(), stem)
            baseline_cnt = count_valid_rules(old_cleaned)
    return stem, fp, merged, baseline_cnt


def compile_rules(skip_network=False):
    report = {
        "fetch_failures": [],
        "downgrade_blocked": [],
        "surge_blocked": [],
        "policy_warnings": [],
        "updated_rules": [],
        "local_locked": [],
        "all_list_changed": False,
        "total_rules": 0,
    }
    qx_rule_dir = "rule/QuantumultX"
    dynamic_upstreams = {}
    locked_locals = set()
    if os.path.exists(qx_rule_dir):
        for fn in sorted(os.listdir(qx_rule_dir)):
            if not fn.endswith(".list") or fn.lower() == "all.list":
                continue
            stem = fn[:-5]
            if stem.lower() in DEPRECATED_RULES:
                continue
            fp = os.path.join(qx_rule_dir, fn)
            up = extract_header_meta(fp).get("upstream", "").strip()
            if up.lower() in ("local", "none", "locked"):
                locked_locals.add(stem.lower())
            elif up.startswith(("http://", "https://")):
                dynamic_upstreams[stem] = (up, fp)

    if not skip_network:
        print("🚀 正在并发抓取并编译 Quantumult X 分流规则 (全动态驱动 + 防降级保护已开启)...")
        if "crypto" not in locked_locals and "crypto" not in {k.lower() for k in dynamic_upstreams}:
            acl4ssr_raw = fetch_data("https://raw.githubusercontent.com/ACL4SSR/ACL4SSR/master/Clash/Ruleset/Cryptocurrency.list")
            if acl4ssr_raw:
                qx_lines = ["# ACL4SSR Crypto 规则库", "# tag: ⛓️ Web3 钱包与基础设施", "# policy: crypto", ""]
                for raw_line in acl4ssr_raw.splitlines():
                    parsed = normalize_rule_line(raw_line)
                    if parsed:
                        rtype, target, _, _ = parsed
                        qx_lines.append(f"{rtype},{target},Crypto")
                fp_crypto = "rule/QuantumultX/crypto.list"
                st = safe_update_rule_file(fp_crypto, preserve_header_meta(fp_crypto, "\n".join(qx_lines)))
                if st == "updated":
                    report["updated_rules"].append("crypto")
                elif st == "blocked":
                    report["downgrade_blocked"].append("crypto")
            else:
                print("⚠️ [抓取失败] crypto (ACL4SSR)")
                report["fetch_failures"].append("crypto")

        dyn_lower = {k.lower() for k in dynamic_upstreams}
        legacy_targets = [
            n for n in UPSTREAM_SYNC_TARGETS
            if n.lower() not in ("crypto", "googlemaps")
            and n.lower() not in dyn_lower
            and n.lower() not in locked_locals
        ]
        with ThreadPoolExecutor(max_workers=8) as pool:
            dyn_futures = {
                pool.submit(_fetch_dynamic_upstream, stem, url, fp): stem
                for stem, (url, fp) in dynamic_upstreams.items()
            }
            leg_futures = {pool.submit(_fetch_single_target, name): name for name in legacy_targets}

            for fut in as_completed(dyn_futures):
                stem = dyn_futures[fut]
                _, fp, merged, baseline_cnt = fut.result()
                if merged and count_valid_rules(merged) > 0:
                    st = safe_update_rule_file(fp, merged, old_baseline_cnt=baseline_cnt)
                    if st == "updated":
                        report["updated_rules"].append(stem)
                    elif st == "blocked":
                        report["downgrade_blocked"].append(stem)
                    elif st == "surge_blocked":
                        report["surge_blocked"].append(stem)
                else:
                    print(f"⚠️ [动态抓取失败] {stem}")
                    report["fetch_failures"].append(stem)

            for fut in as_completed(leg_futures):
                orig_name = leg_futures[fut]
                fname, qx_content = fut.result()
                if qx_content and count_valid_rules(qx_content) > 0:
                    fp_leg = f"rule/QuantumultX/{fname}.list"
                    st = safe_update_rule_file(fp_leg, preserve_header_meta(fp_leg, qx_content))
                    if st == "updated":
                        report["updated_rules"].append(fname)
                    elif st == "blocked":
                        report["downgrade_blocked"].append(fname)
                    elif st == "surge_blocked":
                        report["surge_blocked"].append(fname)
                else:
                    print(f"⚠️ [抓取失败] {orig_name}")
                    report["fetch_failures"].append(fname)
    else:
        # 即使离线编译也确保现有 google.list 完成新顶级域与 no-resolve 增强
        g_path = "rule/QuantumultX/google.list"
        if os.path.exists(g_path):
            with open(g_path, "r", encoding="utf-8", errors="ignore") as gf:
                enhanced = enhance_google_rules(gf.read())
            if safe_update_rule_file(g_path, enhanced) == "updated":
                report["updated_rules"].append("google")

    if "googlemaps" not in {k.lower() for k in dynamic_upstreams} and "googlemaps" not in locked_locals:
        maps_rules = [
            "HOST-SUFFIX,maps.google.com,GoogleMaps",
            "HOST-SUFFIX,maps.googleapis.com,GoogleMaps",
            "HOST-SUFFIX,lh3.googleusercontent.com,GoogleMaps",
            "HOST-SUFFIX,lh4.googleusercontent.com,GoogleMaps",
            "HOST-SUFFIX,lh5.googleusercontent.com,GoogleMaps",
            "HOST-SUFFIX,lh6.googleusercontent.com,GoogleMaps",
            "HOST-SUFFIX,ggpht.com,GoogleMaps",
            "HOST-SUFFIX,photos.l.google.com,GoogleMaps",
            "HOST-KEYWORD,mapcontent,GoogleMaps",
            "HOST-KEYWORD,maps.gstatic.com,GoogleMaps"
        ]
        fp_maps = "rule/QuantumultX/googlemaps.list"
        if safe_update_rule_file(
            fp_maps,
            preserve_header_meta(
                fp_maps,
                "\n".join(["# Google Maps 专用规则", "# tag: 🗺️ 谷歌地图与瓦片切片", "# policy: google", ""] + maps_rules)
            )
        ) == "updated":
            report["updated_rules"].append("googlemaps")

    # 无论在线或离线编译，均按独立黑名单与前序去重配置清洗本地对应规则文件
    excl_cfg = load_exclude_config()
    excl_targets = set(excl_cfg["by_rule"].keys()) | set(excl_cfg["dedup_against"].keys())
    if os.path.exists(qx_rule_dir):
        for fn in sorted(os.listdir(qx_rule_dir)):
            if not fn.endswith(".list") or fn.lower() == "all.list":
                continue
            stem = fn[:-5]
            if stem.lower() not in excl_targets and not excl_cfg["global"]:
                continue
            fp_excl = os.path.join(qx_rule_dir, fn)
            with open(fp_excl, "r", encoding="utf-8", errors="ignore") as ef:
                orig_txt = ef.read()
            cleaned_txt, removed_cnt = apply_exclude_rules(orig_txt, stem, qx_rule_dir=qx_rule_dir)
            if removed_cnt > 0:
                st = safe_update_rule_file(fp_excl, cleaned_txt, min_ratio=0.0)
                if st == "updated":
                    print(f"🧹 [黑名单清洗] {fn} 已过滤 {removed_cnt} 条排除/重叠规则")
                    if stem not in report["updated_rules"]:
                        report["updated_rules"].append(stem)

    total_all, all_changed = build_all_list(policy_warnings=report["policy_warnings"])
    # 统计所有未参与联网抓取的本地锁定/固定规则，供 CI 与 TG 汇报
    if os.path.exists(qx_rule_dir):
        dyn_lower = {k.lower() for k in dynamic_upstreams}
        up_lower = {x.lower() for x in UPSTREAM_SYNC_TARGETS}
        for fn in sorted(os.listdir(qx_rule_dir)):
            if not fn.endswith(".list") or fn.lower() == "all.list":
                continue
            stem = fn[:-5]
            low = stem.lower()
            if low in DEPRECATED_RULES:
                continue
            if low in locked_locals or low == "googlemaps" or (low not in dyn_lower and low not in up_lower):
                report["local_locked"].append(stem)

    report["total_rules"] = total_all
    report["all_list_changed"] = all_changed
    print(f"✅ 聚合规则 all.list 已校验（共 {total_all} 条标准规则，{'有更新' if all_changed else '无实质变动'}）！")
    return report


def host_used_by_rule(host, rules_text):
    """模块规则里真实引用到的域名必须保留，不能被垃圾域名过滤误删"""
    if not host or "*" in host:
        return False
    return host in rules_text or host.replace(".", r"\.") in rules_text


def get_git_file_ref(path, default="main"):
    """返回指定文件最近一次提交的短哈希；若工作区有未提交改动则打印提醒。"""
    try:
        dirty = subprocess.run(
            ["git", "status", "--porcelain", "--", path],
            capture_output=True, text=True, timeout=5
        )
        if dirty.returncode == 0 and dirty.stdout.strip():
            print(f"⚠️ [重写版本提示] {path} 存在未提交改动，请先 commit 该文件后再运行 sync_all.py 以刷新 @commit 号！")
        res = subprocess.run(
            ["git", "log", "-n", "1", "--format=%h", "--", path],
            capture_output=True, text=True, timeout=5
        )
        if res.returncode == 0 and res.stdout.strip():
            return res.stdout.strip()
    except Exception:
        pass
    return default


def assemble_quantumultx_conf(repo_user="Mygodsss", repo_name="wang47", policy_warnings=None):
    qx_conf_path = "Profiles/QuantumultX.conf"
    if not os.path.exists(qx_conf_path):
        return
    with open(qx_conf_path, "r", encoding="utf-8") as f:
        conf_text = f.read()

    defined_policies = parse_defined_qx_policies(qx_conf_path)
    tz = timezone(timedelta(hours=8))
    now_str = datetime.now(tz).strftime("%Y-%m-%d %H:%M:%S")

    filter_remotes = []
    qx_rule_dir = "rule/QuantumultX"
    if os.path.exists(qx_rule_dir):
        all_rules = [
            f[:-5] for f in os.listdir(qx_rule_dir)
            if f.endswith(".list") and f.lower() != "all.list" and f[:-5].lower() not in DEPRECATED_RULES
        ]
        sorted_rules = sorted(all_rules, key=lambda x: (get_rule_meta(x)[2], x.lower()))
        for r in sorted_rules:
            file_path = os.path.join(qx_rule_dir, f"{r}.list")
            valid_cnt = count_valid_rules(open(file_path, "r", encoding="utf-8", errors="ignore").read())
            if valid_cnt == 0:
                continue
            meta_tag, _, _ = get_rule_meta(r)
            header_meta = extract_header_meta(file_path)
            chinese_tag = header_meta.get("tag", meta_tag)
            target_policy = resolve_rule_policy(r, file_path, defined_policies, policy_warnings)
            filter_remotes.append(
                f"https://fastly.jsdelivr.net/gh/{repo_user}/{repo_name}@main/rule/QuantumultX/{r}.list, "
                f"tag={chinese_tag}, force-policy={target_policy}, update-interval=172800, opt-parser=true, enabled=true"
            )

    if filter_remotes and "[filter_remote]" in conf_text:
        conf_text = re.sub(
            r"(\[filter_remote\]\n)(.*?)(?=\n# ─|\n\[|\Z)",
            r"\1" + "\n".join(filter_remotes) + "\n\n",
            conf_text,
            flags=re.DOTALL
        )

    rewrite_remotes = []
    qx_rw_dir = "rewrite/QuantumultX"
    if os.path.exists(qx_rw_dir):
        for f_name in sorted(os.listdir(qx_rw_dir)):
            if not (f_name.endswith(".conf") or f_name.endswith(".snippet")):
                continue
            rw_path = os.path.join(qx_rw_dir, f_name)
            rw_ref = get_git_file_ref(rw_path)
            base = os.path.splitext(f_name)[0]
            chinese_tag = REWRITE_META.get(base.lower(), (f"🧩 {base}", True))[0]
            is_enabled = "true" if REWRITE_META.get(base.lower(), (None, True))[1] else "false"
            rewrite_remotes.append(
                f"https://fastly.jsdelivr.net/gh/{repo_user}/{repo_name}@{rw_ref}/rewrite/QuantumultX/{f_name}, "
                f"tag={chinese_tag}, update-interval=86400, opt-parser=true, enabled={is_enabled}"
            )

    if rewrite_remotes and "[rewrite_remote]" in conf_text:
        conf_text = re.sub(
            r"(\[rewrite_remote\]\n)(.*?)(?=\n# ─|\n\[|\Z)",
            r"\1" + "\n".join(rewrite_remotes) + "\n\n",
            conf_text,
            flags=re.DOTALL
        )

    scanned_items = scan_detection_scripts("Scripts")
    dynamic_tasks = []
    task_keys = [
        "streaming-ui-check", "server-info-pure", "ai-check", "crypto-check", "google-check",
        "流媒体解锁", "节点纯净度", "送中", "交易所合规", "AI智能助手"
    ]

    for it in scanned_items:
        js_ref = get_git_file_ref(it["js_rel"])
        png_ref = get_git_file_ref(it["png_rel"])
        dynamic_tasks.append(
            f"event-interaction https://fastly.jsdelivr.net/gh/{repo_user}/{repo_name}@{js_ref}/{it['js_rel']}?v={it['js_hash']}, "
            f"tag={it['tag']}, "
            f"img-url=https://fastly.jsdelivr.net/gh/{repo_user}/{repo_name}@{png_ref}/{it['png_rel']}, "
            f"enabled=true"
        )
        task_keys.append(it["name"])
        task_keys.append(it["tag"])

    clean_lines = [l for l in conf_text.splitlines() if not any(k in l for k in task_keys)]
    conf_text = "\n".join(clean_lines)

    task_block = "\n".join(dynamic_tasks)
    if "[task_local]" in conf_text:
        conf_text = re.sub(r"(\[task_local\]\n)", rf"\1{task_block}\n", conf_text)
    else:
        conf_text += f"\n\n[task_local]\n{task_block}\n"

    all_qx_mitm_hosts = set()
    junk_pattern = re.compile(
        r"(\.top|\.xyz|\.work|\.vip|\.ltd|bspapp\.com|jxjt888|syshhc|heikeji|laoguikeji|benbenfx|i3zh|bbkj|bpojie|xgjyouhui|guilaile|gongzijx|hkj178|iosoi|lysl2020|xianbaow|blibee|enmonster|caixin|sf-express|taobao\.com|ls\.apple\.com)",
        re.IGNORECASE
    )
    if os.path.exists(qx_rw_dir):
        for f in os.listdir(qx_rw_dir):
            if f.endswith((".conf", ".snippet")):
                base = os.path.splitext(f)[0]
                if not REWRITE_META.get(base.lower(), (None, True))[1]:
                    continue
                with open(os.path.join(qx_rw_dir, f), "r", encoding="utf-8", errors="ignore") as rf:
                    file_lines = rf.read().splitlines()
                    rules_text = "\n".join(
                        l for l in file_lines
                        if l.strip() and not l.strip().startswith(("#", ";", "//", "hostname"))
                    )
                    for line in file_lines:
                        if line.strip().startswith("hostname") and "=" in line:
                            hosts = line.split("=", 1)[1].strip()
                            for h in hosts.split(","):
                                h = h.strip().replace("%append%", "").strip()
                                if not h:
                                    continue
                                parts = (
                                    [p.strip("() ") for p in h.split("|") if p.strip("() ") and not p.strip("() ").startswith(".*")]
                                    if ("(" in h or ")" in h or "|" in h)
                                    else [h]
                                )
                                for sh in parts:
                                    sh = sh.strip()
                                    if sh == "www.google.com*":
                                        sh = "www.google.*"
                                    if sh and (not junk_pattern.search(sh) or host_used_by_rule(sh, rules_text)):
                                        all_qx_mitm_hosts.add(sh)

    if all_qx_mitm_hosts:
        sorted_mitm = ", ".join(sorted(all_qx_mitm_hosts))
        if "[mitm]" in conf_text:
            if re.search(r"hostname\s*=", conf_text):
                conf_text = re.sub(r"hostname\s*=.*", f"hostname = {sorted_mitm}", conf_text)
            else:
                conf_text = conf_text.replace("[mitm]", f"[mitm]\nhostname = {sorted_mitm}")
        else:
            conf_text += f"\n\n[mitm]\nhostname = {sorted_mitm}\n"

    header_stamp = f"# Wang47 Quantumult X 动态配置 - 构建时间: {now_str} (UTC+8)\n"
    if conf_text.startswith("# Wang47 Quantumult X"):
        conf_text = re.sub(r"^# Wang47 Quantumult X.*?\n", header_stamp, conf_text)
    else:
        conf_text = header_stamp + conf_text

    changed = write_if_substantive_changed(
        qx_conf_path,
        conf_text.rstrip() + "\n",
        normalize_fn=_strip_qx_dynamic_tokens
    )
    if changed or not os.path.exists("QuantumultX.conf"):
        shutil.copy(qx_conf_path, "QuantumultX.conf")
        print(f"✅ Profiles/QuantumultX.conf 动态装配完成，共同步 {len(dynamic_tasks)} 项检测组件！")
    else:
        with open(qx_conf_path, "r", encoding="utf-8") as f1, open("QuantumultX.conf", "r", encoding="utf-8") as f2:
            if f1.read() != f2.read():
                shutil.copy(qx_conf_path, "QuantumultX.conf")
                changed = True
        print("ℹ️ Profiles/QuantumultX.conf 无实质变动，跳过时间戳刷新。")
    return changed


VALID_SR_TYPES = {
    "DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD",
    "IP-CIDR", "IP-CIDR6", "IP-ASN", "GEOIP", "USER-AGENT"
}

QX_TO_SR_TYPE = {
    "HOST": "DOMAIN",
    "HOST-SUFFIX": "DOMAIN-SUFFIX",
    "HOST-KEYWORD": "DOMAIN-KEYWORD",
    "IP-CIDR": "IP-CIDR",
    "IP-CIDR6": "IP-CIDR6",
    "IP6-CIDR": "IP-CIDR6",
    "IP-ASN": "IP-ASN",
    "GEOIP": "GEOIP",
    "USER-AGENT": "USER-AGENT",
}


def convert_qx_rules_to_shadowrocket(qx_rule_dir="rule/QuantumultX", sr_rule_dir="rule/Shadowrocket", conf_path="Profiles/QuantumultX.conf", policy_warnings=None):
    """以 QX 规则为唯一源头，自动编译生成 Shadowrocket 独立规则集与全量规则包"""
    if not os.path.exists(qx_rule_dir):
        return 0, False
    os.makedirs(sr_rule_dir, exist_ok=True)
    defined_policies = parse_defined_qx_policies(conf_path)

    def map_sr_pol(pol):
        if pol.lower() == "direct":
            return "DIRECT"
        if pol.lower() == "reject":
            return "REJECT"
        return pol

    all_stems = [
        f[:-5] for f in os.listdir(qx_rule_dir)
        if f.endswith(".list") and f.lower() != "all.list" and f[:-5].lower() not in DEPRECATED_RULES
    ]
    sorted_stems = sorted(all_stems, key=lambda s: (get_rule_meta(s)[2], s.lower()))

    tz = timezone(timedelta(hours=8))
    now_str = datetime.now(tz).strftime("%Y-%m-%d %H:%M:%S")
    sr_master = [
        "# Shadowrocket 全量自动化集成规则表 (与 Quantumult X 实时同步)",
        f"# 更新时间: {now_str} (UTC+8)",
        ""
    ]
    seen_rules = set()
    total_valid = 0
    skipped_wildcards = []

    any_sr_changed = False
    for stem in sorted_stems:
        qx_path = os.path.join(qx_rule_dir, f"{stem}.list")
        sr_path = os.path.join(sr_rule_dir, f"{stem}.list")
        header_meta = extract_header_meta(qx_path)
        meta_tag, _, _ = get_rule_meta(stem)
        file_policy = resolve_rule_policy(stem, qx_path, defined_policies, policy_warnings)
        sr_policy = map_sr_pol(file_policy)

        sr_lines = [
            f"# Shadowrocket 规则集: {header_meta.get('tag', meta_tag)}",
            f"# 同步源: rule/QuantumultX/{stem}.list",
            ""
        ]
        with open(qx_path, "r", encoding="utf-8", errors="ignore") as f:
            for raw_line in f:
                parsed = normalize_rule_line(raw_line)
                if not parsed:
                    continue
                rtype, target, has_no_resolve, _ = parsed
                sr_type = QX_TO_SR_TYPE.get(rtype)
                if not sr_type or sr_type not in VALID_SR_TYPES:
                    if rtype == "HOST-WILDCARD":
                        skipped_wildcards.append(f"{stem}.list:{target}")
                    continue
                if sr_type in ("IP-CIDR", "IP-CIDR6") and has_no_resolve:
                    sr_lines.append(f"{sr_type},{target},no-resolve")
                else:
                    sr_lines.append(f"{sr_type},{target}")

                dedup_key = (sr_type, target.lower())
                if dedup_key not in seen_rules:
                    seen_rules.add(dedup_key)
                    if sr_type in ("IP-CIDR", "IP-CIDR6") and has_no_resolve:
                        sr_master.append(f"{sr_type},{target},{sr_policy},no-resolve")
                    else:
                        sr_master.append(f"{sr_type},{target},{sr_policy}")
                    total_valid += 1

        if write_if_substantive_changed(sr_path, "\n".join(sr_lines) + "\n"):
            any_sr_changed = True

    sr_master.extend([
        "GEOIP,CN,DIRECT",
        "FINAL,兜底分流"
    ])
    master_changed = write_if_substantive_changed(
        os.path.join(sr_rule_dir, "all.list"),
        "\n".join(sr_master) + "\n",
        normalize_fn=_strip_update_time
    )
    any_sr_changed = any_sr_changed or master_changed
    if skipped_wildcards:
        print(f"ℹ️ [跨端提示] Shadowrocket 不支持 HOST-WILDCARD，已跳过 {len(skipped_wildcards)} 条（如 {', '.join(skipped_wildcards[:3])}）")
    print(f"✅ Shadowrocket 规则集校验完成（共 {len(sorted_stems)} 份独立规则 + all.list {total_valid} 条，{'有更新' if any_sr_changed else '无实质变动'}）！")
    return total_valid, any_sr_changed


def _extract_url_host_regex(url_pattern):
    """提取 URL 正则中的 scheme+host 部分（截至协议后的第一个路径斜杠）"""
    sep = r":\/\/" if r":\/\/" in url_pattern else ("://" if "://" in url_pattern else None)
    if not sep:
        return None
    prefix, rest = url_pattern.split(sep, 1)
    # 截断到第一个路径斜杠 / 或 \/
    m_path = re.search(r"(?:\\/|/)", rest)
    host_part = rest[:m_path.start()] if m_path else rest
    return f"{prefix}{sep}{host_part}"


def _host_needed_by_sr_rewrites(host, url_patterns):
    """判断 hostname 是否真的被已迁入小火箭的 URL 重写规则命中，避免多余 MitM 解密"""
    if not host or not url_patterns:
        return False
    clean_host = host.lstrip("-").strip()
    if not clean_host:
        return False

    for pat in url_patterns:
        host_re = _extract_url_host_regex(pat)
        if not host_re:
            continue
        if "*" not in clean_host:
            try:
                if re.match(host_re + r"$", f"https://{clean_host}", re.I) or re.match(host_re + r"$", f"http://{clean_host}", re.I):
                    return True
            except re.error:
                pass
        else:
            # 通配 hostname（如 *.uve.weibo.com / *.api.weibo.* / tnc*-*.zijieapi.com）
            # 检查其非通配主干段是否出现在规则主机正则中
            host_unescaped = host_re.replace(r"\.", ".")
            core_tokens = [t for t in clean_host.split("*") if len(t.strip(".")) >= 4]
            if core_tokens and all(t.strip(".") in host_unescaped for t in core_tokens):
                return True
    return False


def assemble_shadowrocket_conf(repo_user="Mygodsss", repo_name="wang47", policy_warnings=None):
    """从 Profiles/QuantumultX.conf 自动解析策略组与规则绑定，生成 100% 对齐的 Shadowrocket.conf"""
    qx_conf_path = "Profiles/QuantumultX.conf"
    sr_conf_path = "Profiles/Shadowrocket.conf"
    if not os.path.exists(qx_conf_path):
        return

    with open(qx_conf_path, "r", encoding="utf-8") as f:
        qx_text = f.read()

    tz = timezone(timedelta(hours=8))
    now_str = datetime.now(tz).strftime("%Y-%m-%d %H:%M:%S")

    # 解析 QX [policy] 段并转换为 Shadowrocket [Proxy Group]
    policy_match = re.search(r"\[policy\]\n([\s\S]*?)(?=\n\[|\Z)", qx_text)
    sr_biz_groups = []
    sr_region_groups = []

    if policy_match:
        for raw_line in policy_match.group(1).splitlines():
            line = raw_line.strip()
            if not line or line.startswith(("#", ";")):
                continue
            if line.startswith(("static=", "url-latency-benchmark=")):
                is_url_test = line.startswith("url-latency-benchmark=")
                body = line.split("=", 1)[1]
                # 剥离 img-url=...（含其后内容，若在末尾）
                body = re.sub(r",\s*img-url=.*$", "", body)
                if "server-tag-regex=" in body:
                    gname = body.split(",", 1)[0].strip()
                    m_reg = re.search(r"server-tag-regex=(.+?)(?:,\s*(?:check-interval|tolerance|alive-checking)=|$)", body)
                    regex = m_reg.group(1).strip() if m_reg else ""
                    if is_url_test:
                        m_int = re.search(r"check-interval=(\d+)", body)
                        m_tol = re.search(r"tolerance=(\d+)", body)
                        interval = m_int.group(1) if m_int else "600"
                        tolerance = m_tol.group(1) if m_tol else "30"
                        sr_region_groups.append(
                            f"{gname} = url-test,url=http://cp.cloudflare.com/generate_204,"
                            f"interval={interval},tolerance={tolerance},timeout=5,select=0,policy-regex-filter={regex}"
                        )
                    else:
                        sr_region_groups.append(f"{gname} = select,select=0,policy-regex-filter={regex}")
                else:
                    parts = [p.strip() for p in body.split(",") if p.strip()]
                    gname = parts[0]
                    opts = []
                    for p in parts[1:]:
                        if p.lower() == "direct":
                            opts.append("DIRECT")
                        elif p.lower() == "reject":
                            opts.append("REJECT")
                        else:
                            opts.append(p)
                    default_opt = opts[0] if opts else "DIRECT"
                    sr_biz_groups.append(f"{gname} = select,{','.join(opts)},policy-select-name={default_opt}")

    # 生成 [Rule] 段（与 QX [filter_remote] 完全对齐）
    sr_rules = []
    qx_rule_dir = "rule/QuantumultX"
    defined_policies = parse_defined_qx_policies(qx_conf_path)
    if os.path.exists(qx_rule_dir):
        all_rules = [
            f[:-5] for f in os.listdir(qx_rule_dir)
            if f.endswith(".list") and f.lower() != "all.list" and f[:-5].lower() not in DEPRECATED_RULES
        ]
        sorted_rules = sorted(all_rules, key=lambda x: (get_rule_meta(x)[2], x.lower()))
        for r in sorted_rules:
            file_path = os.path.join(qx_rule_dir, f"{r}.list")
            if count_valid_rules(open(file_path, "r", encoding="utf-8", errors="ignore").read()) == 0:
                continue
            pol = resolve_rule_policy(r, file_path, defined_policies, policy_warnings)
            if pol.lower() == "direct":
                pol = "DIRECT"
            elif pol.lower() == "reject":
                pol = "REJECT"
            sr_rules.append(f"RULE-SET,https://fastly.jsdelivr.net/gh/{repo_user}/{repo_name}@main/rule/Shadowrocket/{r}.list,{pol}")

    # 从 QX [filter_local] 动态同步本地兜底规则到 Shadowrocket [Rule] 尾部
    sr_local_rules = []
    local_match = re.search(r"\[filter_local\]\n([\s\S]*?)(?=\n\[|\Z)", qx_text)
    if local_match:
        for raw_line in local_match.group(1).splitlines():
            s = raw_line.strip()
            if not s or s.startswith(("#", ";")):
                continue
            if s.upper().startswith("FINAL,"):
                final_pol = s.split(",", 1)[1].strip()
                if final_pol.lower() == "direct":
                    final_pol = "DIRECT"
                elif final_pol.lower() == "reject":
                    final_pol = "REJECT"
                sr_local_rules.append(f"FINAL,{final_pol}")
                continue
            parsed = normalize_rule_line(s)
            if not parsed:
                continue
            rtype, target, has_no_resolve, exp_pol = parsed
            sr_type = QX_TO_SR_TYPE.get(rtype)
            if not sr_type or sr_type not in VALID_SR_TYPES:
                continue
            pol = exp_pol or "全球代理"
            if pol.lower() == "direct":
                pol = "DIRECT"
            elif pol.lower() == "reject":
                pol = "REJECT"
            if sr_type == "GEOIP":
                target = target.upper()
            if sr_type in ("IP-CIDR", "IP-CIDR6"):
                sr_local_rules.append(f"{sr_type},{target},{pol},no-resolve")
            else:
                sr_local_rules.append(f"{sr_type},{target},{pol}")
    if not sr_local_rules:
        sr_local_rules = [
            "DOMAIN-SUFFIX,githubusercontent.com,AI-Auto",
            "DOMAIN-SUFFIX,jsdelivr.net,AI-Auto",
            "IP-CIDR,10.0.0.0/8,DIRECT,no-resolve",
            "IP-CIDR,127.0.0.0/8,DIRECT,no-resolve",
            "IP-CIDR,172.16.0.0/12,DIRECT,no-resolve",
            "IP-CIDR,192.168.0.0/16,DIRECT,no-resolve",
            "GEOIP,CN,DIRECT",
            "FINAL,兜底分流",
        ]

    # 从 rewrite/QuantumultX 自动提取纯 URL 去广告拦截与跳转规则（100% 与 QX 联动，零 JS 报错风险）
    sr_rewrites = [
        "^https?://(www.)?g.cn https://www.google.com 302",
        "^https?://(www.)?google.cn https://www.google.com 302",
    ]
    sr_mitm_hosts = set()
    sr_rw_sources = {"amapads", "caiyunads", "goofishads", "qishuimusicads", "tiebaads", "weiboads", "soul", "unblockurlinwechat"}
    qx_rw_dir = "rewrite/QuantumultX"
    if os.path.exists(qx_rw_dir):
        for fname in sorted(os.listdir(qx_rw_dir)):
            if not fname.endswith((".conf", ".snippet")):
                continue
            bname = os.path.splitext(fname)[0].lower()
            if bname not in sr_rw_sources:
                continue
            if not REWRITE_META.get(bname, (None, True))[1]:
                continue
            with open(os.path.join(qx_rw_dir, fname), "r", encoding="utf-8", errors="ignore") as rf:
                content_lines = rf.read().splitlines()
            file_patterns = []
            for line in content_lines:
                s = line.strip()
                if not s or s.startswith(("#", ";", "//")):
                    continue
                m_rw = re.match(r"^(\S+)\s+url\s+(reject-200|reject-img|reject-dict|reject)\s*$", s)
                if m_rw:
                    sr_rewrites.append(f"{m_rw.group(1)} - {m_rw.group(2)}")
                    file_patterns.append(m_rw.group(1))
                    continue
                m_302 = re.match(r"^(\S+)\s+url\s+(302|307)\s+(\S+)\s*$", s)
                if m_302:
                    sr_rewrites.append(f"{m_302.group(1)} {m_302.group(3)} {m_302.group(2)}")
                    file_patterns.append(m_302.group(1))
            if file_patterns:
                for line in content_lines:
                    if line.strip().startswith("hostname") and "=" in line:
                        for h in line.split("=", 1)[1].split(","):
                            h = h.strip().replace("%append%", "").strip()
                            if h and "(" not in h and ")" not in h and "|" not in h:
                                if _host_needed_by_sr_rewrites(h, file_patterns):
                                    sr_mitm_hosts.add(h)

    sr_conf_lines = [
        f"# Wang47 Shadowrocket 动态配置 (与 Quantumult X 实时同步) - 构建时间: {now_str} (UTC+8)",
        "# ══════════════════════════════════════════════════════════════════════",
        "#   Wang47 Shadowrocket 旗舰分流配置 (Web3 · AI · 流媒体 · 规则自动同步)",
        f"#   仓库主页: https://github.com/{repo_user}/{repo_name}",
        "# ══════════════════════════════════════════════════════════════════════",
        "",
        "[General]",
        "bypass-system = true",
        "skip-proxy = 192.168.0.0/16, 10.0.0.0/8, 172.16.0.0/12, localhost, *.local, captive.apple.com, *.ccb.com, *.abchina.com.cn, *.psbc.com, www.baidu.com",
        "tun-excluded-routes = 10.0.0.0/8, 127.0.0.0/8, 169.254.0.0/16, 172.16.0.0/12, 192.0.0.0/24, 192.0.2.0/24, 192.88.99.0/24, 192.168.0.0/16, 198.51.100.0/24, 203.0.113.0/24, 224.0.0.0/4, 255.255.255.255/32",
        "dns-server = https://doh.pub/dns-query, https://dns.alidns.com/dns-query, 223.5.5.5, 119.29.29.29",
        "fallback-dns-server = system",
        "ipv6 = false",
        "prefer-ipv6 = false",
        "dns-direct-system = false",
        "icmp-auto-reply = true",
        "always-reject-url-rewrite = false",
        "private-ip-answer = true",
        "dns-direct-fallback-proxy = true",
        "hijack-dns = 8.8.8.8:53, 8.8.4.4:53",
        "udp-policy-not-supported-behaviour = REJECT",
        "block-quic = all-proxy",
        f"update-url = https://fastly.jsdelivr.net/gh/{repo_user}/{repo_name}@main/Profiles/Shadowrocket.conf",
        "",
        "[Proxy]",
        "# 节点由 Shadowrocket 订阅提供，导入配置后添加您的机场订阅即可自动按地区归类。",
        "",
        "[Proxy Group]",
        "# 1. 业务场景主控面板 (与 QX 策略组完全对齐)",
        *sr_biz_groups,
        "",
        "# 2. 地区与专线节点池 (自动测速优选 + 静态边缘地区)",
        *sr_region_groups,
        "",
        "[Rule]",
        "# 远程精细分流规则集 (与 QX 同步并按优先级排列)",
        *sr_rules,
        "",
        "# 本地兜底与规则更新源保障 (与 QX [filter_local] 实时同步)",
        *sr_local_rules,
        "",
        "[Host]",
        "localhost = 127.0.0.1",
        "",
        "[URL Rewrite]",
        *sr_rewrites,
        ""
    ]
    if sr_mitm_hosts:
        sr_conf_lines.extend([
            "[MITM]",
            "skip-server-cert-verify = false",
            f"hostname = {', '.join(sorted(sr_mitm_hosts))}",
            ""
        ])

    changed = write_if_substantive_changed(
        sr_conf_path,
        "\n".join(sr_conf_lines),
        normalize_fn=_strip_sr_dynamic_tokens
    )
    if changed or not os.path.exists("Shadowrocket.conf"):
        shutil.copy(sr_conf_path, "Shadowrocket.conf")
        print(f"✅ Profiles/Shadowrocket.conf 自动装配完成（同步 {len(sr_biz_groups)} 个业务组 + {len(sr_region_groups)} 个地区池）！")
    else:
        with open(sr_conf_path, "r", encoding="utf-8") as f1, open("Shadowrocket.conf", "r", encoding="utf-8") as f2:
            if f1.read() != f2.read():
                shutil.copy(sr_conf_path, "Shadowrocket.conf")
                changed = True
        print("ℹ️ Profiles/Shadowrocket.conf 无实质变动，跳过时间戳刷新。")
    return changed


def validate_deliverables(conf_path="QuantumultX.conf", all_list_path="rule/QuantumultX/all.list"):
    """交付前强校验：确保主配置、优先级元数据、单规则文件与全量包无悬空/遗漏/语法错误"""
    defined = parse_defined_qx_policies(conf_path)
    errors = []

    # 校验所有生效中的规则文件均已登记 RULE_META 顺位，且无不可解析的非法行
    qx_rule_dir = os.path.dirname(all_list_path) or "rule/QuantumultX"
    if os.path.exists(qx_rule_dir):
        for fn in sorted(os.listdir(qx_rule_dir)):
            if not fn.endswith(".list") or fn.lower() == "all.list":
                continue
            stem = fn[:-5]
            if stem.lower() in DEPRECATED_RULES:
                continue
            fp = os.path.join(qx_rule_dir, fn)
            hmeta = extract_header_meta(fp)
            if stem.lower() not in RULE_META and "priority" not in hmeta:
                errors.append(f"{qx_rule_dir}/{fn} 未在文件头声明 # priority: 且未在 RULE_META 注册顺位")
            with open(fp, "r", encoding="utf-8", errors="ignore") as rf:
                for idx, raw_line in enumerate(rf, 1):
                    s = raw_line.strip()
                    if not s or s.startswith(("#", ";", "//")):
                        continue
                    if normalize_rule_line(s) is None:
                        errors.append(f"{fp}:L{idx} 规则语法无法解析: {s}")
                        if len(errors) > 10:
                            break
            if len(errors) > 10:
                break

    with open(conf_path, "r", encoding="utf-8") as f:
        for idx, line in enumerate(f, 1):
            m = re.search(r"force-policy=([^,\s]+)", line)
            if m and m.group(1) not in defined:
                errors.append(f"{conf_path}:L{idx} 引用未定义策略组 '{m.group(1)}'")
            m_loc = re.match(r"^(?:host|host-suffix|host-keyword|ip-cidr|geoip)\s*,\s*[^,]+\s*,\s*([^,\s]+)", line.strip(), re.I)
            if m_loc and m_loc.group(1) not in defined:
                errors.append(f"{conf_path}:L{idx} 本地规则引用未定义策略组 '{m_loc.group(1)}'")

    if os.path.exists(all_list_path):
        with open(all_list_path, "r", encoding="utf-8") as f:
            for idx, line in enumerate(f, 1):
                s = line.strip()
                if not s or s.startswith("#"):
                    continue
                parts = [p.strip() for p in s.split(",")]
                if len(parts) < 3:
                    errors.append(f"{all_list_path}:L{idx} 规则列数不足 3 列: {s}")
                    continue
                pol = parts[2]
                if pol not in defined:
                    errors.append(f"{all_list_path}:L{idx} 引用未定义策略组 '{pol}'")
                    if len(errors) > 10:
                        break

    if errors:
        raise RuntimeError("❌ 配置完整性自检未通过:\n  - " + "\n  - ".join(errors))

    # 同步校验 Shadowrocket.conf 与 rule/Shadowrocket/all.list
    sr_conf_path = "Shadowrocket.conf"
    sr_all_path = "rule/Shadowrocket/all.list"
    if os.path.exists(sr_conf_path):
        sr_text = open(sr_conf_path, encoding="utf-8").read()
        sr_groups = {"DIRECT", "REJECT"}
        in_pg = False
        for line in sr_text.splitlines():
            s = line.strip()
            if s == "[Proxy Group]":
                in_pg = True
                continue
            if s.startswith("[") and s != "[Proxy Group]":
                in_pg = False
            if in_pg and "=" in s and not s.startswith("#"):
                sr_groups.add(s.split("=", 1)[0].strip())
        in_rule = False
        for idx, line in enumerate(sr_text.splitlines(), 1):
            s = line.strip()
            if s == "[Rule]":
                in_rule = True
                continue
            if s.startswith("[") and s != "[Rule]":
                in_rule = False
            if in_rule and s and not s.startswith("#"):
                parts = [p.strip() for p in s.split(",")]
                pol = parts[-1] if parts[-1].lower() != "no-resolve" else parts[-2]
                if pol not in sr_groups:
                    raise RuntimeError(f"❌ Shadowrocket.conf:L{idx} 引用未定义策略组 '{pol}'")
    if os.path.exists(sr_all_path):
        for idx, line in enumerate(open(sr_all_path, encoding="utf-8"), 1):
            s = line.strip()
            if not s or s.startswith("#"):
                continue
            parts = [p.strip() for p in s.split(",")]
            if parts[0] == "FINAL":
                continue
            if len(parts) < 3:
                raise RuntimeError(f"❌ {sr_all_path}:L{idx} 规则列数不足 3 列: {s}")

    print("🛡️ 双端交付前完整性强校验 100% 通过（QX + Shadowrocket 零悬空策略组、零残缺规则）！")


def update_readme_markdown(qx_rule_dir="rule/QuantumultX", readme_path="README.md", repo_user="Mygodsss", repo_name="wang47", force_time_update=False):
    if not os.path.exists(readme_path):
        return False
    tz = timezone(timedelta(hours=8))
    now_str = datetime.now(tz).strftime("%Y-%m-%d %H:%M:%S")
    with open(readme_path, "r", encoding="utf-8") as f:
        old_text = f.read()
    text = old_text

    all_cnt = 0
    all_list_file = os.path.join(qx_rule_dir, "all.list")
    if os.path.exists(all_list_file):
        all_cnt = count_valid_rules(open(all_list_file, "r", encoding="utf-8", errors="ignore").read())

    text = re.sub(
        r"(<!-- SYNC_TIME_START -->).*?(<!-- SYNC_TIME_END -->)",
        rf"\g<1>`{now_str} (UTC+8)`\g<2>",
        text
    )
    text = re.sub(
        r"(<!-- TOTAL_RULES_START -->).*?(<!-- TOTAL_RULES_END -->)",
        rf"\g<1>`{all_cnt:,}` 条\g<2>",
        text
    )

    tools = scan_detection_scripts("Scripts")
    tool_rows = [f"| **{t['tag']}** | {t['icon']} | {t['desc']} | [查看源码]({t['js_rel']}) |" for t in tools]
    tools_table = "\n".join(["| 体检组件 | 图标 | 检测维度说明 | 脚本源码 |", "| :--- | :---: | :--- | :---: |"] + tool_rows)
    if "<!-- TOOLS_TABLE_START -->" in text and "<!-- TOOLS_TABLE_END -->" in text:
        text = re.sub(
            r"<!-- TOOLS_TABLE_START -->[\s\S]*?<!-- TOOLS_TABLE_END -->",
            f"<!-- TOOLS_TABLE_START -->\n{tools_table}\n<!-- TOOLS_TABLE_END -->",
            text
        )

    file_map_ci = {}
    if os.path.exists(qx_rule_dir):
        for fn in os.listdir(qx_rule_dir):
            if fn.endswith(".list") and fn.lower() != "all.list" and fn[:-5].lower() not in DEPRECATED_RULES:
                stem = fn[:-5]
                file_map_ci[stem.lower()] = stem

        cat_sections = []
        placed_stems = set()
        dynamic_cats = {k: list(v) for k, v in RULES_MAP.items()}
        for low_stem, real_stem in sorted(file_map_ci.items(), key=lambda kv: (get_rule_meta(kv[1])[2], kv[1].lower())):
            already = any(low_stem == it.lower() for items in dynamic_cats.values() for it in items)
            if not already:
                fp = os.path.join(qx_rule_dir, f"{real_stem}.list")
                cat_name = extract_header_meta(fp).get("category", "🌐 扩展动态分流")
                dynamic_cats.setdefault(cat_name, []).append(real_stem)

        defined_policies = parse_defined_qx_policies("Profiles/QuantumultX.conf")
        for cat_title, items in dynamic_cats.items():
            cat_rows = [
                f"#### {cat_title}",
                "",
                "| 服务名称 | 规则条数 | 默认策略组 | QX 订阅直链 | 小火箭订阅直链 |",
                "| :--- | :---: | :---: | :---: | :---: |"
            ]
            has_item = False
            for item_name in items:
                real_stem = file_map_ci.get(item_name.lower())
                if not real_stem or real_stem.lower() in placed_stems:
                    continue
                placed_stems.add(real_stem.lower())
                fp = os.path.join(qx_rule_dir, f"{real_stem}.list")
                cnt = count_valid_rules(open(fp, "r", encoding="utf-8", errors="ignore").read())
                header_meta = extract_header_meta(fp)
                meta_tag, _, _ = get_rule_meta(real_stem, fp)
                tag = header_meta.get("tag", meta_tag)
                pol = resolve_rule_policy(real_stem, fp, defined_policies)
                qx_url = f"https://fastly.jsdelivr.net/gh/{repo_user}/{repo_name}@main/rule/QuantumultX/{real_stem}.list"
                sr_url = f"https://fastly.jsdelivr.net/gh/{repo_user}/{repo_name}@main/rule/Shadowrocket/{real_stem}.list"
                cat_rows.append(f"| {tag} | `{cnt:,}` 条 | `{pol}` | [`QX`]({qx_url}) | [`Shadowrocket`]({sr_url}) |")
                has_item = True
            if has_item:
                cat_sections.extend(cat_rows + [""])

        if "<!-- ROUTING_CATS_START -->" in text and "<!-- ROUTING_CATS_END -->" in text:
            text = re.sub(
                r"<!-- ROUTING_CATS_START -->[\s\S]*?<!-- ROUTING_CATS_END -->",
                "<!-- ROUTING_CATS_START -->\n" + "\n".join(cat_sections).rstrip() + "\n<!-- ROUTING_CATS_END -->",
                text
            )

        sorted_stems = sorted(file_map_ci.values(), key=lambda x: (get_rule_meta(x)[2], x.lower()))
        all_rows = []
        for idx, stem in enumerate(sorted_stems, 1):
            fp = os.path.join(qx_rule_dir, f"{stem}.list")
            cnt = count_valid_rules(open(fp, "r", encoding="utf-8", errors="ignore").read())
            header_meta = extract_header_meta(fp)
            meta_tag, _, _ = get_rule_meta(stem)
            tag = header_meta.get("tag", meta_tag)
            pol = resolve_rule_policy(stem, fp, defined_policies)
            all_rows.append(f"| `{idx:02d}` | {tag} | `{cnt:,}` 条 | `{pol}` | [查看文件](rule/QuantumultX/{stem}.list) |")

        text = re.sub(
            r"(点击展开：查看全量\s*)\d+(\s*项规则执行优先级顺序总表)",
            rf"\g<1>{len(all_rows)}\g<2>",
            text
        )

        full_table = "\n".join(
            ["| 匹配顺位 | 分流业务标签 | 规则行数 | 默认绑定策略 | 仓库路径 |", "| :---: | :--- | :---: | :---: | :---: |"] + all_rows
        )
        if "<!-- RULE_TABLE_START -->" in text and "<!-- RULE_TABLE_END -->" in text:
            text = re.sub(
                r"<!-- RULE_TABLE_START -->[\s\S]*?<!-- RULE_TABLE_END -->",
                f"<!-- RULE_TABLE_START -->\n{full_table}\n<!-- RULE_TABLE_END -->",
                text
            )

    if os.path.exists("rewrite/QuantumultX"):
        qx_rw_files = sorted([f for f in os.listdir("rewrite/QuantumultX") if f.endswith((".conf", ".snippet"))])
        if qx_rw_files:
            qx_rows = ["| 模块功能说明 | 类型 | 默认开关 | 独立远程订阅直链 |", "| :--- | :---: | :---: | :--- |"]
            for rf in qx_rw_files:
                bname = os.path.splitext(rf)[0]
                tag, enabled = REWRITE_META.get(bname.lower(), (f"🧩 {bname}", True))
                state_str = "✅ 默认启用" if enabled else "⏸️ 按需开启"
                rw_ref = get_git_file_ref(os.path.join("rewrite/QuantumultX", rf))
                qx_rows.append(
                    f"| **{tag}** | `{rf.split('.')[-1].upper()}` | {state_str} | "
                    f"[`{rf}`](https://fastly.jsdelivr.net/gh/{repo_user}/{repo_name}@{rw_ref}/rewrite/QuantumultX/{rf}) |"
                )
            rw_table = "\n".join(qx_rows)
            if "<!-- REWRITE_TABLE_START -->" in text and "<!-- REWRITE_TABLE_END -->" in text:
                text = re.sub(
                    r"<!-- REWRITE_TABLE_START -->[\s\S]*?<!-- REWRITE_TABLE_END -->",
                    f"<!-- REWRITE_TABLE_START -->\n{rw_table}\n<!-- REWRITE_TABLE_END -->",
                    text
                )

    if "tracker.png" not in text:
        text = text.rstrip() + '\n\n<img src="https://tg-bot-controller.mygods.workers.dev/tracker.png" width="0" height="0" style="display:none;" />\n'

    if not force_time_update and _strip_readme_sync_time(old_text) == _strip_readme_sync_time(text):
        print("ℹ️ README.md 数据与表格无实质变动，跳过时间戳刷新。")
        return False

    write_file(readme_path, text)
    print(f"🎉 README.md 旗舰门面动态渲染完成，实时聚合 {all_cnt:,} 条规则与 {len(tools)} 项体检组件！")
    return True


if __name__ == "__main__":
    import argparse as _argparse
    parser = _argparse.ArgumentParser()
    parser.add_argument("--local-only", action="store_true", help="跳过远程抓包，仅做本地编译与校验")
    parser.add_argument("--report-json", default=os.environ.get("SYNC_REPORT_PATH", ""), help="输出执行报告 JSON 路径")
    args = parser.parse_args()

    compile_report = compile_rules(skip_network=args.local_only)
    qx_changed = assemble_quantumultx_conf(repo_user="Mygodsss", repo_name="wang47", policy_warnings=compile_report["policy_warnings"])
    _, sr_rules_changed = convert_qx_rules_to_shadowrocket(policy_warnings=compile_report["policy_warnings"])
    sr_conf_changed = assemble_shadowrocket_conf(repo_user="Mygodsss", repo_name="wang47", policy_warnings=compile_report["policy_warnings"])
    validate_deliverables()

    substantive_changed = bool(
        compile_report["updated_rules"]
        or compile_report["all_list_changed"]
        or qx_changed
        or sr_rules_changed
        or sr_conf_changed
    )
    readme_changed = False
    try:
        readme_changed = update_readme_markdown(force_time_update=substantive_changed)
    except Exception as e:
        print(f"⚠️ [文档渲染告警] README.md 更新失败（已隔离，不影响规则与配置交付）: {e}")
    substantive_changed = substantive_changed or readme_changed

    compile_report["substantive_changed"] = substantive_changed
    compile_report["qx_conf_changed"] = qx_changed
    compile_report["sr_rules_changed"] = sr_rules_changed
    compile_report["sr_conf_changed"] = sr_conf_changed
    compile_report["readme_changed"] = readme_changed

    if args.report_json:
        write_file(args.report_json, json.dumps(compile_report, ensure_ascii=False, indent=2) + "\n")

    print("\n🚀 [All Done] Wang47 双端全动态规则与自检引擎执行完毕！")
