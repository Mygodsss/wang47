/**
 * Quantumult X 节点纯净度多源深度体检引擎 (绑定选中节点 · 多源取严零造假)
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

    // 拿到真实出口 IP 后，并发查询更严格的 ProxyCheck 与 Scamalytics 风控库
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

    // 多源交叉风控判定（取严原则：任意一家报风险即计入）
    const isHosting = (who?.security?.hosting === true) ||
        (qry?.risk?.is_datacenter === true) ||
        (scam?.datacenter === true) ||
        /hosting|server/i.test(String(pcheck?.type || "")) ||
        /oracle|amazon|aws|google|microsoft|azure|digitalocean|vultr|linode|akamai|hetzner|ovh|alibaba|tencent|cloudflare|hosting|cloud|server|datacenter|compute|vps|colo|cdn/i.test(`${org} ${asn}`);

    const isProxy = (who?.security?.proxy === true) ||
        (qry?.risk?.is_proxy === true) ||
        (pcheck?.proxy === "yes") ||
        (scam?.proxy === true);

    const isVpn = (who?.security?.vpn === true) ||
        (qry?.risk?.is_vpn === true) ||
        /vpn/i.test(String(pcheck?.type || "")) ||
        (scam?.vpn === true);

    const isTor = (who?.security?.tor === true) ||
        (qry?.risk?.is_tor === true) ||
        /tor/i.test(String(pcheck?.type || "")) ||
        (scam?.tor === true);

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

    let scoreText = "⚠️ 风控库均超时未返回（不予评级）";
    let rankBadge = "⚪ 无法评级 (请重试)";
    let aiFriendly = "⚪ 未知 (风控库未响应)";

    if (scoreValues.length > 0) {
        const maxScore = Math.max(...scoreValues);
        scoreText = `${maxScore} / 100 (${scoreParts.join(" · ")})`;

        if (maxScore > 75 || isTor) {
            rankBadge = "🔴 等级 D (高风险 · 极易被封控)";
            aiFriendly = "🔴 很差 (高风险/极易触发验证或封号)";
        } else if (maxScore >= 50 || isProxy || isVpn) {
            rankBadge = "🟠 等级 C (中高风险 · 存在风控限制)";
            aiFriendly = "🟠 较弱 (已被标记代理/VPN，易弹验证)";
        } else if (maxScore >= 25) {
            rankBadge = "🟡 等级 B (中低风险 · 注意风控)";
            aiFriendly = "🟡 一般 (存在一定风控概率)";
        } else if (isHosting) {
            // 数据中心机房即使欺诈分很低，也不会被风控系统当作高纯净家宽
            rankBadge = "🟡 等级 B (机房 IP · 常规可用)";
            aiFriendly = "🟡 良好 (机房段，严格站点易受限)";
        } else {
            rankBadge = "🟢 等级 A (高纯净 · 低风控风险)";
            aiFriendly = "🟢 极佳 (非机房低风控)";
        }
    }

    const ipCategory = isHosting ? "🏢 数据中心机房 (IDC/Hosting)" : "🏠 非机房/疑似住宅宽带";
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
        `📊 欺诈评分：${scoreText}`,
        `🚨 威胁标记：Proxy: ${isProxy ? "是" : "否"} | VPN: ${isVpn ? "是" : "否"} | Tor: ${isTor ? "是" : "否"}`,
        `✨ 纯净评级：${rankBadge}`,
        `────────────────────`,
        `• 区域提示：${locNote}`,
        `• 风控评估：${aiFriendly}`
    ];

    const messageText = lines.join("\n");
    $done({
        title: `${flag} ${country} 节点真实出口体检`,
        message: messageText,
        content: messageText
    });
}

inspectNode();
