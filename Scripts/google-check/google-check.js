/**
 * Google 全生态服务深度体检 (绑定选中节点 · 严谨版)
 */
const targetPolicy = (typeof $environment !== "undefined")
    ? ($environment.params || $environment.executeNode || "")
    : "";

const $ = {
    get: (url, cb, extraOpts = {}) => {
        const opt = {
            url: url,
            timeout: 6,
            opts: Object.assign(targetPolicy ? { policy: targetPolicy } : {}, extraOpts)
        };
        if (typeof $task !== "undefined") {
            $task.fetch(opt).then(r => cb(null, r, r.body), e => cb(e, null, null));
        } else if (typeof $httpClient !== "undefined") {
            const hcOpt = { url: url, timeout: 6 };
            if (targetPolicy) hcOpt.policy = targetPolicy;
            if (extraOpts.redirection === false) hcOpt["auto-redirect"] = false;
            $httpClient.get(hcOpt, cb);
        } else {
            cb("Unsupported environment", null, null);
        }
    },
    done: (obj) => $done(obj)
};

let results = {
    searchCountry: "⚠️ 未能获取",
    songZhong: "⚠️ 检测超时",
    riskLevel: "⚠️ 检测超时",
    youtubeGL: "⚠️ 检测超时",
    gemini: "⚠️ 检测超时"
};

let completed = 0;
function finish() {
    completed++;
    if (completed >= 3) {
        const header = targetPolicy ? `📍 检测节点/策略：${targetPolicy}\n────────────────────` : "";
        const lines = [
            header,
            `🌐 搜索归属: ${results.searchCountry}`,
            `🛡️ 送中判定: ${results.songZhong}`,
            `🚦 风控评级: ${results.riskLevel}`,
            `🎬 油管生态: ${results.youtubeGL}`,
            `✨ Gemini AI: ${results.gemini}`
        ].filter(Boolean);
        const msg = lines.join("\n");
        $.done({ title: "🔍 Google 全生态服务深度体检", message: msg, content: msg });
    }
}

$.get("https://www.google.com/search?q=114514", (err, resp, body) => {
    if (!err && resp) {
        const loc = String((resp.headers && (resp.headers["location"] || resp.headers["Location"])) || "");
        if (resp.statusCode === 429 || loc.includes("/sorry/")) {
            results.riskLevel = "🔴 高风控 (触发人机验证)";
            results.searchCountry = "⚠️ 触发验证无法判定";
            results.songZhong = "⚠️ 需验证后判定";
        } else if (resp.statusCode >= 200 && resp.statusCode < 400) {
            results.riskLevel = "🟢 优良 (无验证码拦截)";
            if (body) {
                const glMatch = body.match(/countryCode['"]?\s*[:=]\s*['"]([A-Z]{2})['"]/i) || body.match(/,"([A-Z]{2})",/);
                if (glMatch && glMatch[1]) {
                    const code = glMatch[1].toUpperCase();
                    if (code === "CN") {
                        results.searchCountry = "🇨🇳 中国 (CN)";
                        results.songZhong = "🔴 疑似已送中 (CN)";
                    } else if (code === "HK") {
                        results.searchCountry = "🇭🇰 中国香港 (HK)";
                        results.songZhong = "🟡 香港地区 (部分 AI 受限)";
                    } else {
                        results.searchCountry = `🌍 ${code}`;
                        results.songZhong = "🟢 原生未送中";
                    }
                } else {
                    results.searchCountry = "🌍 国际通用";
                    results.songZhong = "🟢 正常可用";
                }
            }
        } else {
            results.riskLevel = `⚠️ 状态异常 (${resp.statusCode})`;
        }
    }
    finish();
}, { redirection: false });

$.get("https://www.youtube.com/premium", (err, resp, body) => {
    if (!err && resp) {
        if (body && body.includes("Premium is not available in your country")) {
            results.youtubeGL = "🔴 地区不支持 Premium";
        } else if (resp.statusCode >= 200 && resp.statusCode < 400) {
            const glMatch = body ? body.match(/"gl":"([A-Z]{2})"/) : null;
            results.youtubeGL = glMatch ? `🟢 畅通 (${glMatch[1]})` : "🟢 畅通";
        } else {
            results.youtubeGL = `⚠️ 状态异常 (${resp.statusCode})`;
        }
    }
    finish();
});

$.get("https://gemini.google.com/", (err, resp, body) => {
    if (!err && resp) {
        const loc = String((resp.headers && (resp.headers["location"] || resp.headers["Location"])) || "");
        if (resp.statusCode === 403 || resp.statusCode === 451 || loc.includes("unsupported") || (body && body.includes("unsupported"))) {
            results.gemini = "🔴 地区不支持";
        } else if (resp.statusCode >= 200 && resp.statusCode < 400) {
            results.gemini = "🟢 可用";
        } else {
            results.gemini = `⚠️ 异常 (${resp.statusCode})`;
        }
    }
    finish();
}, { redirection: false });
