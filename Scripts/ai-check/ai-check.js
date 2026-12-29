/**
 * Quantumult X 全球主流 AI 可用性与送中并发诊断 (绑定选中节点 · 极简对齐版)
 */
const targetPolicy = (typeof $environment !== "undefined")
    ? ($environment.params || $environment.executeNode || "")
    : "";

const UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36";

function fetchUrl(url, extraOpts = {}) {
    return new Promise(resolve => {
        const { headers, ...qxOpts } = extraOpts;
        const req = {
            url: url,
            timeout: 5,
            opts: Object.assign(targetPolicy ? { policy: targetPolicy } : {}, qxOpts)
        };
        if (headers) req.headers = headers;
        if (typeof $task !== "undefined") {
            $task.fetch(req).then(
                r => resolve({ ok: true, status: r.statusCode, headers: r.headers || {}, body: r.body || "" }),
                () => resolve({ ok: false, status: 0, headers: {}, body: "" })
            );
        } else if (typeof $httpClient !== "undefined") {
            const hcReq = { url: url, timeout: 5 };
            if (headers) hcReq.headers = headers;
            if (targetPolicy) hcReq.policy = targetPolicy;
            if (qxOpts.redirection === false) hcReq["auto-redirect"] = false;
            $httpClient.get(hcReq, (err, resp, body) => {
                if (err || !resp) resolve({ ok: false, status: 0, headers: {}, body: "" });
                else resolve({ ok: true, status: resp.status || resp.statusCode || 0, headers: resp.headers || {}, body: body || "" });
            });
        } else {
            resolve({ ok: false, status: 0, headers: {}, body: "" });
        }
    });
}

// 兼容 HTTP 103 Early Hints 与正常 2xx/3xx 响应
function isOkStatus(code) {
    return code === 103 || (code >= 200 && code < 400);
}

// 状态置左固定 2 字 + 全角竖线：在 iOS 非等宽字体下实现像素级垂直对齐
function formatLine(state, name, loc = "") {
    const tag = loc ? ` (${loc})` : "";
    if (state === "cn") return `🔴 送中 ｜ ${name} (CN)`;
    if (state === "region") return `🔴 受限 ｜ ${name}${tag}`;
    if (state === "risk") return `🟡 拦截 ｜ ${name}${tag}`;
    if (state === "timeout") return `⚪ 超时 ｜ ${name}`;
    return `🟢 可用 ｜ ${name}${tag}`;
}

const STRICT_BLOCKED = new Set(["HK", "MO", "RU", "BY", "KP", "IR", "SY", "CU"]);
const SANCTION_BLOCKED = new Set(["RU", "BY", "KP", "IR", "SY", "CU"]);

async function checkChatGPT() {
    const [tr, comp] = await Promise.all([
        fetchUrl("https://chatgpt.com/cdn-cgi/trace"),
        fetchUrl("https://api.openai.com/compliance/cookie_requirements")
    ]);
    if (!tr.ok && !comp.ok) return formatLine("timeout", "ChatGPT");

    const locMatch = tr.ok ? tr.body.match(/loc=([A-Z]{2})/) : null;
    const loc = locMatch ? locMatch[1] : "";
    if (loc === "CN") return formatLine("cn", "ChatGPT", "CN");

    if (comp.ok && /unsupported_country/i.test(comp.body)) {
        return formatLine("region", "ChatGPT", STRICT_BLOCKED.has(loc) ? loc : "");
    }
    if (STRICT_BLOCKED.has(loc)) {
        return formatLine("region", "ChatGPT", loc);
    }
    if (comp.ok && (comp.status === 403 || /cf-mitigated|Just a moment|Attention Required/i.test(comp.body))) {
        return formatLine("risk", "ChatGPT", loc);
    }
    return formatLine("ok", "ChatGPT", loc);
}

async function checkTraceAI(name, traceUrl, homeUrl, blockedSet) {
    const [tr, home] = await Promise.all([
        fetchUrl(traceUrl),
        fetchUrl(homeUrl, { redirection: false })
    ]);
    if (!tr.ok && !home.ok) return formatLine("timeout", name);

    const locMatch = tr.ok ? tr.body.match(/loc=([A-Z]{2})/) : null;
    const loc = locMatch ? locMatch[1] : "";
    if (loc === "CN") return formatLine("cn", name, "CN");

    const locHeader = home.ok ? String(home.headers["location"] || home.headers["Location"] || "").toLowerCase() : "";
    if (
        (loc && blockedSet.has(loc)) ||
        (home.ok && (home.status === 451 || /unsupported|unavailable|blocked/i.test(locHeader)))
    ) {
        return formatLine("region", name, loc);
    }
    if (
        home.ok &&
        (home.status === 403 || /cf-mitigated/i.test(JSON.stringify(home.headers)) || /Just a moment|Attention Required/i.test(home.body))
    ) {
        return formatLine("risk", name, loc);
    }
    if ((home.ok && isOkStatus(home.status)) || loc) {
        return formatLine("ok", name, loc);
    }
    return formatLine("risk", name, loc);
}

async function checkGemini() {
    const [gem, yt] = await Promise.all([
        fetchUrl("https://gemini.google.com/", { redirection: false }),
        fetchUrl("https://www.youtube.com/premium", {
            headers: { "User-Agent": UA, "Accept-Language": "en-US,en;q=0.9" }
        })
    ]);
    if (!gem.ok && !yt.ok) return formatLine("timeout", "Gemini");

    let loc = "";
    if (yt.ok && yt.body) {
        const m = yt.body.match(/"gl"\s*:\s*"([A-Z]{2})"/i);
        if (m && m[1]) loc = m[1].toUpperCase();
        else if (yt.body.includes("www.google.cn")) loc = "CN";
    }
    if (loc === "CN") return formatLine("cn", "Gemini", "CN");

    const locHeader = gem.ok ? String(gem.headers["location"] || gem.headers["Location"] || "").toLowerCase() : "";
    if (locHeader.includes("google.cn") || (gem.ok && /,2,1,200,"CHN"/.test(gem.body))) {
        return formatLine("cn", "Gemini", "CN");
    }
    if (gem.ok && (gem.status === 429 || locHeader.includes("/sorry/"))) {
        return formatLine("risk", "Gemini", loc);
    }
    if (
        (loc && SANCTION_BLOCKED.has(loc)) ||
        (gem.ok &&
            (gem.status === 403 ||
                gem.status === 451 ||
                /unsupported|unavailable|\/faq|support\.google\.com/.test(locHeader) ||
                gem.body.includes("unsupported")))
    ) {
        return formatLine("region", "Gemini", loc);
    }
    if (!gem.ok || isOkStatus(gem.status)) {
        return formatLine("ok", "Gemini", loc);
    }
    return formatLine("risk", "Gemini", loc);
}

async function checkMuseAI() {
    const [muse, meta, ig] = await Promise.all([
        fetchUrl("https://muse.ai/robots.txt"),
        fetchUrl("https://www.meta.ai/", {
            headers: {
                "User-Agent": "Twitterbot/1.0",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.9"
            }
        }),
        fetchUrl("https://www.instagram.com/", {
            headers: {
                "User-Agent": UA,
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.9",
                "Sec-Fetch-Dest": "document",
                "Sec-Fetch-Mode": "navigate",
                "Sec-Fetch-Site": "none"
            }
        })
    ]);
    if (!muse.ok && !meta.ok && !ig.ok) return formatLine("timeout", "Muse");

    // 1. 提取 Meta 内部同源 GeoIP 国家码（优先 Instagram PolarisSiteData，其次 Meta AI tosRegion/locale）
    let loc = "";
    if (ig.ok && ig.body) {
        const igMatch =
            ig.body.match(/"PolarisSiteData"\s*,\s*\[\]\s*,\s*\{\s*"country_code"\s*:\s*"([A-Za-z]{2})"/) ||
            ig.body.match(/"country_code"\s*:\s*"([A-Za-z]{2})"/);
        if (igMatch && igMatch[1]) loc = igMatch[1].toUpperCase();
    }
    if (!loc && meta.ok && meta.body) {
        const tosMatch = meta.body.match(
            /\\?"isAllowed\\?"[^,]*,[^,]*\\?"blockReason\\?"[^,]*,[^,]*\\?"tosRegion\\?"\s*:\s*\\?"([A-Z]{2})\\?"/
        );
        if (tosMatch && tosMatch[1]) {
            const raw = tosMatch[1] === "UK" ? "GB" : tosMatch[1];
            if (raw !== "EU" && raw !== "RO") loc = raw;
        }
        if (!loc) {
            const codeMatch =
                meta.body.match(/\\?"code\\?"\s*:\s*\\?"[a-z]{2}_([A-Z]{2})\\?"/) ||
                meta.body.match(/\\?"locale\\?"\s*:\s*\\?"[a-z]{2}_([A-Z]{2})\\?"/);
            if (codeMatch && codeMatch[1]) loc = codeMatch[1].toUpperCase();
        }
    }

    if (loc === "CN") return formatLine("cn", "Muse", "CN");

    // 2. 借助 Twitterbot SSR 拿到的 isAllowed / GeoBlocked 判定真实区域准入（禁止盲目兜底绿灯）
    const metaBody = (meta.ok && meta.body) ? meta.body : "";
    const allowMatch = metaBody.match(/\\?"isAllowed\\?"\s*:\s*(true|false)/i);
    const allowed = allowMatch ? allowMatch[1].toLowerCase() : "";
    const geoBlocked =
        /AbraGeoBlockedErrorRoot|GeoBlockedError|not (yet )?available in your country|isn't available in your country|unavailable in your region/i.test(metaBody);

    if (
        allowed === "false" ||
        geoBlocked ||
        (loc && STRICT_BLOCKED.has(loc)) ||
        (meta.ok && (meta.status === 403 || meta.status === 451)) ||
        (muse.ok && muse.status === 451)
    ) {
        return formatLine("region", "Muse", loc);
    }

    const challenged =
        (meta.ok && (meta.status === 429 || /executeChallenge|Temporarily Blocked/i.test(metaBody))) ||
        (muse.ok && muse.status === 403);
    if (challenged) {
        return formatLine("risk", "Muse", loc);
    }

    const metaConfirmedOk =
        allowed === "true" || /KadabraRootContainer|AbraRoot|AbraHomeRoot/i.test(metaBody);
    if ((muse.ok && isOkStatus(muse.status)) && (metaConfirmedOk || loc)) {
        return formatLine("ok", "Muse", loc);
    }
    if (!muse.ok) return formatLine("timeout", "Muse");
    return formatLine("risk", "Muse", loc);
}

async function main() {
    const results = await Promise.all([
        checkChatGPT(),
        checkTraceAI("Claude", "https://claude.ai/cdn-cgi/trace", "https://claude.ai/", STRICT_BLOCKED),
        checkGemini(),
        checkMuseAI(),
        checkTraceAI("Grok", "https://grok.com/cdn-cgi/trace", "https://grok.com/", SANCTION_BLOCKED),
        checkTraceAI("Perplexity", "https://www.perplexity.ai/cdn-cgi/trace", "https://www.perplexity.ai/", SANCTION_BLOCKED),
        checkTraceAI("Copilot", "https://copilot.microsoft.com/cdn-cgi/trace", "https://copilot.microsoft.com/", SANCTION_BLOCKED),
        checkTraceAI("Poe", "https://poe.com/cdn-cgi/trace", "https://poe.com/login", SANCTION_BLOCKED),
        checkTraceAI("Mistral", "https://chat.mistral.ai/cdn-cgi/trace", "https://chat.mistral.ai/", SANCTION_BLOCKED)
    ]);

    const cleanNode = targetPolicy ? targetPolicy.split(/[|｜]/)[0].trim() : "当前默认路由";
    const message = [`节点：${cleanNode}`, "────────────", ...results].join("\n");
    $done({
        title: "AI 可用性诊断",
        message: message,
        content: message
    });
}

main();
