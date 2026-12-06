/**
 * Quantumult X 节点纯净度多源深度体检引擎 (全数字透明版 · 明确机房 · 不以机房硬降级)
 */
const targetPolicy = (typeof $environment !== "undefined")
    ? ($environment.params || $environment.executeNode || "")
    : "";

function getFlag(code) {
    if (!code || code.length !== 2) return "🌐";
    return String.fromCodePoint(...code.toUpperCase().split("").map(c => 127397 + c.charCodeAt(0)));
}

function fetchRaw(url, headers = {}) {
    return new Promise(resolve => {
        const req = {
            url: url,
            timeout: 5,
            headers: {
                "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15",
                ...headers
            },
            opts: targetPolicy ? { policy: targetPolicy } : {}
        };
        if (typeof $task !== "undefined") {
            $task.fetch(req).then(
                resp => resolve(resp && resp.body ? resp.body : null),
                () => resolve(null)
            );
        } else {
            resolve(null);
        }
    });
}

async function fetchJson(url) {
    const body = await fetchRaw(url);
    if (!body) return null;
    try { return JSON.parse(body); }
    catch (e) { return null; }
}

function parseScamalytics(html) {
    if (!html || typeof html !== "string") return null;
    const scoreMatch = html.match(/Fraud Score:\s*(\d+)/i);
    if (!scoreMatch) return null;
    const score = parseInt(scoreMatch[1], 10);
    const hasYes = label => new RegExp(`<th>\\s*${label}\\s*</th>(?:(?!</tr>)[\\s\\S])*?<div[^>]*class="risk\\s+yes"`, "i").test(html);
    return {
        score: isNaN(score) ? null : score,
        vpn: hasYes("Anonymizing VPN"),
        proxy: hasYes("Public Proxy"),
        tor: hasYes("Tor Exit Node"),
        datacenter: hasYes("Datacenter")
    };
}

function identifyProviderBrand(org, asn) {
    const text = `${org} ${asn}`;
    const brands = [
        [/oracle/i, "Oracle (甲骨文云)"],
        [/amazon|aws/i, "AWS (亚马逊云)"],
        [/google|gcp/i, "Google Cloud (谷歌云)"],
        [/microsoft|azure/i, "Microsoft Azure (微软云)"],
        [/digitalocean/i, "DigitalOcean"],
        [/vultr|choopa|constant/i, "Vultr"],
        [/linode|akamai/i, "Akamai / Linode"],
        [/hetzner/i, "Hetzner"],
        [/ovh/i, "OVHcloud"],
        [/cloudflare/i, "Cloudflare"],
        [/alibaba|aliyun/i, "阿里云 (Alibaba Cloud)"],
        [/tencent/i, "腾讯云 (Tencent Cloud)"],
        [/huawei/i, "华为云 (Huawei Cloud)"],
        [/bandwagon|it7/i, "搬瓦工 (IT7)"]
    ];
    for (const [re, name] of brands) {
        if (re.test(text)) return name;
    }
    return org || "未知机构";
}

async function inspectNode() {
    const [who, qry] = await Promise.all([
        fetchJson("https://ipwho.is/"),
        fetchJson("https://api.ipquery.io/?format=json")
    ]);

    const ip = who?.ip || qry?.ip;
    if (!ip) {
        const tip = `⚠️ 节点「${targetPolicy || "默认"}」出口查询超时，请检查连通性。`;
        $done({ title: "节点深度体检", message: tip, content: tip });
        return;
    }

    // 拿到真实出口 IP 后，并发查询 ProxyCheck 与 Scamalytics 风控库
    const [pcheckRaw, scamHtml] = await Promise.all([
        fetchJson(`https://proxycheck.io/v2/${encodeURIComponent(ip)}?vpn=1&risk=1&asn=1`),
        fetchRaw(`https://scamalytics.com/ip/${encodeURIComponent(ip)}`)
    ]);
    const pcheck = (pcheckRaw && pcheckRaw.status === "ok" && pcheckRaw[ip]) ? pcheckRaw[ip] : null;
    const scam = parseScamalytics(scamHtml);

    const country = who?.country || pcheck?.country || qry?.location?.country || "未知国家";
    const countryCode = who?.country_code || pcheck?.isocode || qry?.location?.country_code || "";
    const flag = getFlag(countryCode);
    const region = who?.region || pcheck?.region || qry?.location?.state || "";
    const city = who?.city || pcheck?.city || qry?.location?.city || "";
    const geoText = [country, region, city].filter(Boolean).join(" · ");
    const tzName = who?.timezone?.id || pcheck?.timezone || qry?.location?.timezone || "未知";

    // 提取真实 ASN 与运营商（绝不硬编码假值）
    let asn = "未获取";
    if (who?.connection?.asn && who.connection.asn !== 0) {
        asn = `AS${who.connection.asn}`;
    } else if (pcheck?.asn) {
        asn = String(pcheck.asn).startsWith("AS") ? String(pcheck.asn) : `AS${pcheck.asn}`;
    } else if (qry?.isp?.asn && !String(qry.isp.asn).includes("AS0")) {
        asn = String(qry.isp.asn).startsWith("AS") ? String(qry.isp.asn) : `AS${qry.isp.asn}`;
    }
    const org = who?.connection?.org || pcheck?.organisation || pcheck?.provider || who?.connection?.isp || qry?.isp?.org || qry?.isp?.isp || "未知运营商";
    const netType = who?.type || (ip.includes(":") ? "IPv6" : "IPv4");
    const brandName = identifyProviderBrand(org, asn);

    // 1. 客观机房/宽带属性识别（仅作客观归属展示，不直接对欺诈分硬降级）
    const isHosting = (who?.security?.hosting === true) ||
        (qry?.risk?.is_datacenter === true) ||
        (scam?.datacenter === true) ||
        /hosting|server/i.test(String(pcheck?.type || "")) ||
        /oracle|amazon|aws|google|microsoft|azure|digitalocean|vultr|linode|akamai|hetzner|ovh|alibaba|tencent|huawei|bandwagon|it7|cloudflare|hosting|cloud|server|datacenter|compute|vps|colo|cdn/i.test(`${org} ${asn}`);

    const ipCategory = isHosting
        ? `🏢 数据中心机房 · ${brandName}`
        : `🏠 非机房/宽带运营商 · ${brandName}`;

    // 2. 分源威胁标记明细（清晰列出哪家库报警）
    const proxyHits = [];
    if (who?.security?.proxy === true) proxyHits.push("ipwho");
    if (qry?.risk?.is_proxy === true) proxyHits.push("ipquery");
    if (pcheck?.proxy === "yes") proxyHits.push("ProxyCheck");
    if (scam?.proxy === true) proxyHits.push("Scam");

    const vpnHits = [];
    if (who?.security?.vpn === true) vpnHits.push("ipwho");
    if (qry?.risk?.is_vpn === true) vpnHits.push("ipquery");
    if (/vpn/i.test(String(pcheck?.type || ""))) vpnHits.push(`ProxyCheck(${pcheck.type})`);
    if (scam?.vpn === true) vpnHits.push("Scam");

    const torHits = [];
    if (who?.security?.tor === true) torHits.push("ipwho");
    if (qry?.risk?.is_tor === true) torHits.push("ipquery");
    if (/tor/i.test(String(pcheck?.type || ""))) torHits.push("ProxyCheck");
    if (scam?.tor === true) torHits.push("Scam");

    const threatText = [
        `Proxy:${proxyHits.length ? proxyHits.join("/") : "无"}`,
        `VPN:${vpnHits.length ? vpnHits.join("/") : "无"}`,
        `Tor:${torHits.length ? torHits.join("/") : "无"}`
    ].join(" | ");

    // 3. 纯数字欺诈与纯净度计算（只按各库真实打分计算，不用机房属性强行扣分）
    const scoreParts = [];
    const scoreValues = [];
    if (pcheck && typeof pcheck.risk === "number") {
        const s = Math.min(Math.max(pcheck.risk, 0), 100);
        scoreValues.push(s);
        scoreParts.push(`ProxyCheck:${s}`);
    }
    if (scam && typeof scam.score === "number") {
        const s = Math.min(Math.max(scam.score, 0), 100);
        scoreValues.push(s);
        scoreParts.push(`Scam:${s}`);
    }
    if (qry && qry.risk && typeof qry.risk.risk_score === "number") {
        const s = Math.min(Math.max(qry.risk.risk_score, 0), 100);
        scoreValues.push(s);
        scoreParts.push(`ipquery:${s}`);
    }

    let riskLine = "⚠️ 风控库均超时未返回（无法评分）";
    let purityLine = "⚪ 无法计算 (风控库未响应)";
    let rankBadge = "⚪ 无法评级 (请重试)";

    if (scoreValues.length > 0) {
        const maxScore = Math.max(...scoreValues);
        const avgScore = Math.round(scoreValues.reduce((a, b) => a + b, 0) / scoreValues.length);
        const avgPurity = 100 - avgScore;
        const strictPurity = 100 - maxScore;

        riskLine = `均值 ${avgScore}/100 · 峰值 ${maxScore}/100 (${scoreParts.join(" · ")})`;
        purityLine = `均值 ${avgPurity}% · 最严 ${strictPurity}%`;

        // 仅依据欺诈分与实际威胁标记评级
        if (maxScore > 75 || torHits.length > 0) {
            rankBadge = `🔴 高风险 (峰值分 ${maxScore})`;
        } else if (maxScore >= 50 || proxyHits.length > 0 || vpnHits.length > 0) {
            rankBadge = `🟠 中高风险 (峰值分 ${maxScore} · 有代理/VPN标记)`;
        } else if (maxScore >= 25) {
            rankBadge = `🟡 中低风险 (峰值分 ${maxScore})`;
        } else {
            rankBadge = `🟢 低风险 (峰值分 ${maxScore} · 无代理标记)`;
        }
    }

    // 4. 同网段关联设备数（来自 ProxyCheck 实测数字）
    let subnetLine = "未返回";
    if (pcheck && pcheck.devices) {
        const addrCnt = typeof pcheck.devices.address === "number" ? pcheck.devices.address : "未知";
        const subCnt = typeof pcheck.devices.subnet === "number" ? pcheck.devices.subnet : "未知";
        subnetLine = `同段活跃代理 ${subCnt} 个 · 本IP记录 ${addrCnt} 个`;
    }

    const locNote = (countryCode === "CN" || countryCode === "HK" || countryCode === "MO")
        ? "🟡 港/澳/陆地区受部分海外 AI 限制"
        : `🟢 海外地区 (${countryCode || "未知"})`;

    const lines = [
        `🎯 检测对象：${targetPolicy || "当前默认路由"}`,
        `📍 出口地址：${ip} (${netType})`,
        `🗺️ 地理归属：${flag} ${geoText}`,
        `⏱️ 当地时区：${tzName}`,
        `🏢 骨干自治：${asn} · ${org}`,
        `────────────────────`,
        `🛡️ 节点属性：${ipCategory}`,
        `📊 欺诈风险：${riskLine}`,
        `💧 ＩＰ纯净：${purityLine}`,
        `🕸️ 网段关联：${subnetLine}`,
        `🚨 威胁明细：${threatText}`,
        `✨ 风险结论：${rankBadge}`,
        `────────────────────`,
        `• 区域提示：${locNote}`
    ];

    const messageText = lines.join("\n");
    $done({
        title: `${flag} ${country} 节点真实出口体检`,
        message: messageText,
        content: messageText
    });
}

inspectNode();
