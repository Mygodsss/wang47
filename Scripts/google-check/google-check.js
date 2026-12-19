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
    searchCode: "",
    youtubeCode: "",
    blockedByCaptcha: false,
    searchStatus: 0,
    riskLevel: "⚠️ 检测超时",
    youtubeGL: "⚠️ 检测超时",
    gemini: "⚠️ 检测超时"
};

let completed = 0;
function finish() {
    completed++;
    if (completed >= 3) {
        let searchCountry = "⚪ 未知归属";
        let songZhong = "⚠️ 检测超时";
        if (results.blockedByCaptcha) {
            searchCountry = "⚠️ 触发验证无法判定";
            songZhong = "⚠️ 需验证后判定";
        } else if (results.searchStatus > 0) {
            const code = results.searchCode || results.youtubeCode;
            const suffix = (!results.searchCode && results.youtubeCode) ? " (参考YT)" : "";
            if (code === "CN") {
                searchCountry = `🇨🇳 中国 (CN)${suffix}`;
                songZhong = "🔴 疑似已送中 (CN)";
            } else if (code === "HK") {
                searchCountry = `🇭🇰 中国香港 (HK)${suffix}`;
                songZhong = "🟡 香港地区 (部分 AI 受限)";
            } else if (code) {
                searchCountry = `🌍 ${code}${suffix}`;
                songZhong = "🟢 原生未送中";
            } else {
                searchCountry = "⚪ 未识别国家码";
                songZhong = "🟡 未见送中标记 (未触发验证)";
            }
        }
        const header = targetPolicy ? `📍 检测节点/策略：${targetPolicy}\n────────────────────` : "";
        const lines = [
            header,
            `🌐 搜索归属: ${searchCountry}`,
            `🛡️ 送中判定: ${songZhong}`,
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
        const status = resp.statusCode || resp.status || 0;
        results.searchStatus = status;
        const loc = String((resp.headers && (resp.headers["location"] || resp.headers["Location"])) || "");
        if (status === 429 || loc.includes("/sorry/")) {
            results.blockedByCaptcha = true;
            results.riskLevel = "🔴 高风控 (触发人机验证)";
        } else if (status >= 200 && status < 400) {
            results.riskLevel = "🟢 优良 (无验证码拦截)";
            if (body) {
                const glMatch = body.match(/countryCode['"]?\s*[:=]\s*['"]([A-Z]{2})['"]/i) || body.match(/,"([A-Z]{2})",/);
                if (glMatch && glMatch[1]) {
                    results.searchCode = glMatch[1].toUpperCase();
                }
            }
        } else {
            results.riskLevel = `⚠️ 状态异常 (${status})`;
        }
    }
    finish();
}, { redirection: false });

$.get("https://www.youtube.com/premium", (err, resp, body) => {
    if (!err && resp) {
        const status = resp.statusCode || resp.status || 0;
        if (body && body.includes("Premium is not available in your country")) {
            results.youtubeGL = "🔴 地区不支持 Premium";
        } else if (status >= 200 && status < 400) {
            const glMatch = body ? body.match(/"gl":"([A-Z]{2})"/) : null;
            if (glMatch && glMatch[1]) {
                results.youtubeCode = glMatch[1].toUpperCase();
                results.youtubeGL = `🟢 畅通 (${results.youtubeCode})`;
            } else {
                results.youtubeGL = "🟢 畅通";
            }
        } else {
            results.youtubeGL = `⚠️ 状态异常 (${status})`;
        }
    }
    finish();
});

$.get("https://gemini.google.com/", (err, resp, body) => {
    if (!err && resp) {
        const status = resp.statusCode || resp.status || 0;
        const loc = String((resp.headers && (resp.headers["location"] || resp.headers["Location"])) || "");
        if (status === 403 || status === 451 || loc.includes("unsupported") || (body && body.includes("unsupported"))) {
            results.gemini = "🔴 地区不支持";
        } else if (status >= 200 && status < 400) {
            results.gemini = "🟢 页面可达";
        } else {
            results.gemini = `⚠️ 异常 (${status})`;
        }
    }
    finish();
}, { redirection: false });
