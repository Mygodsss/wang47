/**
 * Quantumult X 节点纯净度五维深度体检引擎 (绑定选中节点 · 零造假严谨版)
 */
const targetPolicy = (typeof $environment !== "undefined")
    ? ($environment.params || $environment.executeNode || "")
    : "";

function getFlag(code) {
    if (!code || code.length !== 2) return "🌐";
    return String.fromCodePoint(...code.toUpperCase().split("").map(c => 127397 + c.charCodeAt(0)));
}

function fetchJson(url) {
    return new Promise(resolve => {
        const req = {
            url: url,
            timeout: 5,
            opts: targetPolicy ? { policy: targetPolicy } : {}
        };
        if (typeof $task !== "undefined") {
            $task.fetch(req).then(
                resp => {
                    try { resolve(JSON.parse(resp.body)); }
                    catch (e) { resolve(null); }
                },
                () => resolve(null)
            );
        } else {
            resolve(null);
        }
    });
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

    const country = who?.country || qry?.location?.country || "未知国家";
    const countryCode = who?.country_code || qry?.location?.country_code || "";
    const flag = getFlag(countryCode);
    const region = who?.region || qry?.location?.state || "";
    const city = who?.city || qry?.location?.city || "";
    const geoText = [country, region, city].filter(Boolean).join(" · ");
    const tzName = who?.timezone?.id || qry?.location?.timezone || "未知";

    // 提取真实 ASN 与运营商（绝不硬编码假值）
    let asn = "未获取";
    if (who?.connection?.asn && who.connection.asn !== 0) {
        asn = `AS${who.connection.asn}`;
    } else if (qry?.isp?.asn && !String(qry.isp.asn).includes("AS0")) {
        asn = String(qry.isp.asn).startsWith("AS") ? String(qry.isp.asn) : `AS${qry.isp.asn}`;
    }
    const org = who?.connection?.org || who?.connection?.isp || qry?.isp?.org || qry?.isp?.isp || "未知运营商";
    const netType = who?.type || (ip.includes(":") ? "IPv6" : "IPv4");

    // 真实风控数据判定（超时未拿到绝不伪造满分）
    const hasRiskApi = (qry && qry.risk && typeof qry.risk.risk_score === "number");
    const isHosting = (who?.security?.hosting === true) || (qry?.risk?.is_datacenter === true) ||
        /hosting|cloud|server|datacenter|compute|vps|colo|cdn/i.test(`${org} ${asn}`);
    const isProxy = (who?.security?.proxy === true) || (qry?.risk?.is_proxy === true);
    const isVpn = (who?.security?.vpn === true) || (qry?.risk?.is_vpn === true);
    const isTor = (who?.security?.tor === true) || (qry?.risk?.is_tor === true);

    let scoreText = "⚠️ 风控库超时未返回（不予评级）";
    let rankBadge = "⚪ 无法评级 (请重试)";
    let aiFriendly = "⚪ 未知 (风控库未响应)";

    if (hasRiskApi) {
        const riskScore = Math.min(Math.max(qry.risk.risk_score, 0), 100);
        scoreText = `${riskScore} / 100`;
        if (riskScore > 75) {
            rankBadge = "🔴 等级 D (高风险 · 易被封控)";
            aiFriendly = "🔴 较弱 (易触发验证码或封控)";
        } else if (riskScore > 45) {
            rankBadge = "🟠 等级 C (中等 · 存在限制)";
            aiFriendly = "🟡 一般 (偶现人机验证)";
        } else if (riskScore > 25) {
            rankBadge = "🟡 等级 B (良好 · 标准机房)";
            aiFriendly = "🟢 良好 (主流服务可用)";
        } else {
            rankBadge = "🟢 等级 A (低风险 · 推荐)";
            aiFriendly = "🟢 极佳 (低风控风险)";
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
