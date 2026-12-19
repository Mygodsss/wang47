/**
 * Quantumult X 全球主流 AI 可用性并发诊断 (绑定选中节点 · 严谨版)
 */
const targetPolicy = (typeof $environment !== "undefined")
    ? ($environment.params || $environment.executeNode || "")
    : "";

function fetchUrl(url, extraOpts = {}) {
    return new Promise(resolve => {
        const req = {
            url: url,
            timeout: 5,
            opts: Object.assign(targetPolicy ? { policy: targetPolicy } : {}, extraOpts)
        };
        if (typeof $task !== "undefined") {
            $task.fetch(req).then(
                r => resolve({ ok: true, status: r.statusCode, headers: r.headers || {}, body: r.body || "" }),
                () => resolve({ ok: false, status: 0, headers: {}, body: "" })
            );
        } else if (typeof $httpClient !== "undefined") {
            $httpClient.get({ url: url, timeout: 5 }, (err, resp, body) => {
                if (err || !resp) resolve({ ok: false, status: 0, headers: {}, body: "" });
                else resolve({ ok: true, status: resp.status || resp.statusCode || 0, headers: resp.headers || {}, body: body || "" });
            });
        } else {
            resolve({ ok: false, status: 0, headers: {}, body: "" });
        }
    });
}

const BLOCKED_AI_COUNTRIES = new Set(["CN", "HK", "MO", "RU", "BY", "KP", "IR", "SY", "CU"]);

async function checkTraceService(label, traceUrl, apiUrl) {
    const [tr, api] = await Promise.all([
        fetchUrl(traceUrl),
        apiUrl ? fetchUrl(apiUrl, { redirection: false }) : Promise.resolve(null)
    ]);
    if (!tr.ok) return `${label}：⚠️ 超时未响应`;
    const locMatch = tr.body.match(/loc=([A-Z]{2})/);
    const loc = locMatch ? locMatch[1] : "未知";
    if (BLOCKED_AI_COUNTRIES.has(loc)) {
        return `${label}：🔴 地区受限 (${loc})`;
    }
    if (api && api.ok) {
        if (api.status === 403 || api.status === 451) {
            return `${label}：🟡 出口 (${loc}) · 触发风控/拦截 (${api.status})`;
        }
        if (api.status >= 200 && api.status < 400) {
            return `${label}：🟢 畅通 (${loc})`;
        }
    }
    return `${label}：🟢 出口支持 (${loc})`;
}

async function checkGemini() {
    const r = await fetchUrl("https://gemini.google.com/", { redirection: false });
    if (!r.ok) return "✨ Google Gemini ：⚠️ 超时未响应";
    const locHeader = String(r.headers["location"] || r.headers["Location"] || "").toLowerCase();
    if (r.status === 403 || r.status === 451 || locHeader.includes("unsupported") || locHeader.includes("sorry") || r.body.includes("unsupported")) {
        return "✨ Google Gemini ：🔴 地区不支持";
    }
    if (r.status >= 200 && r.status < 400) {
        return "✨ Google Gemini ：🟢 页面可达";
    }
    return `✨ Google Gemini ：⚠️ 异常 (${r.status})`;
}

async function checkStandard(label, url) {
    const r = await fetchUrl(url, { redirection: false });
    if (!r.ok) return `${label}：⚠️ 超时未响应`;
    const locHeader = String(r.headers["location"] || r.headers["Location"] || "").toLowerCase();
    if (r.status === 451 || locHeader.includes("unsupported") || locHeader.includes("blocked") || locHeader.includes("unavailable")) {
        return `${label}：🔴 地区受限 (${r.status})`;
    }
    if (r.status === 403 || /cf-mitigated/i.test(JSON.stringify(r.headers)) || r.body.includes("Just a moment") || r.body.includes("Attention Required")) {
        return `${label}：🟡 拦截/需人机验证 (${r.status})`;
    }
    if (r.status >= 200 && r.status < 300) return `${label}：🟢 畅通`;
    if (r.status >= 300 && r.status < 400) return `${label}：🟢 可达 (跳转 ${r.status})`;
    return `${label}：⚠️ 状态异常 (${r.status})`;
}

async function main() {
    const results = await Promise.all([
        checkTraceService("🧠 OpenAI ChatGPT", "https://chatgpt.com/cdn-cgi/trace", "https://chatgpt.com/"),
        checkTraceService("🎭 Claude AI     ", "https://claude.ai/cdn-cgi/trace", "https://claude.ai/"),
        checkGemini(),
        checkStandard("⚡ xAI Grok      ", "https://grok.com/"),
        checkStandard("🔎 Perplexity AI ", "https://www.perplexity.ai/"),
        checkStandard("🪟 微软 Copilot  ", "https://copilot.microsoft.com/"),
        checkStandard("💬 Poe (Quora)   ", "https://poe.com/login"),
        checkStandard("🇫🇷 Mistral AI    ", "https://chat.mistral.ai/"),
        checkStandard("🚀 Groq 推理     ", "https://groq.com/")
    ]);

    const nodeTag = targetPolicy ? `📍 检测节点/策略：${targetPolicy}` : "📍 检测路径：当前默认路由";
    const message = [nodeTag, "────────────────────", ...results].join("\n");
    $done({
        title: "🤖 全球 AI 可用性诊断 (真实出口)",
        message: message,
        content: message
    });
}

main();
