/**
 * Quantumult X 全球主流 AI 可用性与送中并发诊断 (绑定选中节点 · 严谨对齐版)
 */
const targetPolicy = (typeof $environment !== "undefined")
    ? ($environment.params || $environment.executeNode || "")
    : "";

const UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36";

function getHeader(headers, name) {
    if (!headers) return "";
    const target = name.toLowerCase();
    for (const k of Object.keys(headers)) {
        if (k.toLowerCase() === target) return String(headers[k] || "");
    }
    return "";
}

function fetchUrl(url, extraOpts = {}) {
    return new Promise(resolve => {
        const { headers, ...qxOpts } = extraOpts;
        const reqHeaders = Object.assign(
            { "User-Agent": UA, "Accept-Language": "en-US,en;q=0.9" },
            headers || {}
        );
        const req = {
            url: url,
            timeout: 5,
            headers: reqHeaders,
            opts: Object.assign(targetPolicy ? { policy: targetPolicy } : {}, qxOpts)
        };
        if (typeof $task !== "undefined") {
            $task.fetch(req).then(
                r => resolve({ ok: true, status: r.statusCode, headers: r.headers || {}, body: r.body || "" }),
                () => resolve({ ok: false, status: 0, headers: {}, body: "" })
            );
        } else if (typeof $httpClient !== "undefined") {
            const hcReq = { url: url, timeout: 5, headers: reqHeaders };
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

function isOkStatus(code) {
    return code === 103 || (code >= 200 && code < 400);
}

function isCfChallenge(resp) {
    if (!resp || !resp.ok) return false;
    if (/challenge/i.test(getHeader(resp.headers, "cf-mitigated"))) return true;
    return /Just a moment|Attention Required|cf-chl-bypass/i.test(resp.body || "");
}

function parseTraceLoc(resp) {
    if (!resp || !resp.ok || !resp.body) return "";
    const m = resp.body.match(/loc=([A-Z]{2})/);
    return m ? m[1] : "";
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

const ISO3_TO_ISO2 = {
    CHN: "CN", USA: "US", HKG: "HK", MAC: "MO", TWN: "TW", JPN: "JP",
    SGP: "SG", KOR: "KR", GBR: "GB", DEU: "DE", FRA: "FR", CAN: "CA",
    AUS: "AU", NLD: "NL", IND: "IN", MYS: "MY", THA: "TH", VNM: "VN",
    PHL: "PH", IDN: "ID", BRA: "BR", MEX: "MX", TUR: "TR", ARE: "AE",
    CHE: "CH", SWE: "SE", NOR: "NO", FIN: "FI", DNK: "DK", ESP: "ES",
    ITA: "IT", POL: "PL", IRL: "IE", NZL: "NZ", RUS: "RU", BLR: "BY",
    IRN: "IR", PRK: "KP", SYR: "SY", CUB: "CU"
};

async function checkChatGPT() {
    const [tr, comp, ios] = await Promise.all([
        fetchUrl("https://chatgpt.com/cdn-cgi/trace"),
        fetchUrl("https://api.openai.com/compliance/cookie_requirements", {
            headers: {
                "Accept": "*/*",
                "Authorization": "Bearer null",
                "Content-Type": "application/json",
                "Origin": "https://platform.openai.com",
                "Referer": "https://platform.openai.com/"
            }
        }),
        fetchUrl("https://ios.chat.openai.com/", {
            headers: {
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
            }
        })
    ]);
    if (!comp.ok && !ios.ok) return formatLine("timeout", "ChatGPT");

    const loc = parseTraceLoc(tr);
    if (loc === "CN") return formatLine("cn", "ChatGPT", "CN");

    const compRegionBlocked = comp.ok && /unsupported_country|not available in your country/i.test(comp.body);
    const iosRegionBlocked = ios.ok && /unsupported_country/i.test(ios.body);
    if (compRegionBlocked || iosRegionBlocked || (loc && STRICT_BLOCKED.has(loc))) {
        return formatLine("region", "ChatGPT", STRICT_BLOCKED.has(loc) ? loc : "");
    }

    const iosVpnBlocked = ios.ok && /\bVPN\b|disallowed_isp/i.test(ios.body);
    if (
        iosVpnBlocked ||
        isCfChallenge(comp) ||
        isCfChallenge(ios) ||
        (comp.ok && comp.status === 429) ||
        (ios.ok && (ios.status === 403 || ios.status === 429))
    ) {
        return formatLine("risk", "ChatGPT", loc);
    }

    if ((comp.ok && comp.status > 0 && comp.status < 500) || (ios.ok && isOkStatus(ios.status))) {
        return formatLine("ok", "ChatGPT", loc);
    }
    return formatLine("risk", "ChatGPT", loc);
}

async function checkClaude() {
    const [tr, api, home] = await Promise.all([
        fetchUrl("https://claude.ai/cdn-cgi/trace"),
        fetchUrl("https://api.anthropic.com/v1/messages"),
        fetchUrl("https://claude.ai/", { redirection: false })
    ]);
    if (!api.ok && !home.ok) return formatLine("timeout", "Claude");

    const loc = parseTraceLoc(tr);
    if (loc === "CN") return formatLine("cn", "Claude", "CN");

    const locHeader = home.ok ? getHeader(home.headers, "location").toLowerCase() : "";
    if (locHeader.includes("app-unavailable-in-region") || (loc && STRICT_BLOCKED.has(loc))) {
        return formatLine("region", "Claude", loc);
    }
    if (isCfChallenge(api) || isCfChallenge(home) || (api.ok && api.status === 429)) {
        return formatLine("risk", "Claude", loc);
    }
    if ((api.ok && (api.status === 403 || api.status === 451)) || (home.ok && home.status === 451)) {
        return formatLine("region", "Claude", loc);
    }
    if (
        (api.ok && (api.status === 400 || api.status === 401 || api.status === 405 || api.status === 200)) ||
        (home.ok && isOkStatus(home.status))
    ) {
        return formatLine("ok", "Claude", loc);
    }
    return formatLine("risk", "Claude", loc);
}

async function checkGemini() {
    const [gem, yt] = await Promise.all([
        fetchUrl("https://gemini.google.com/app?hl=en", {
            redirection: false,
            headers: { "Cookie": "CONSENT=YES+cb.20220301-11-p0.en+FX+700" }
        }),
        fetchUrl("https://www.youtube.com/premium")
    ]);
    if (!gem.ok) return formatLine("timeout", "Gemini");

    // 优先提取 Gemini /app 自身的 ISO3 定位码（防 YouTube 未送中但 Gemini 独立送中）
    let gemLoc = "";
    if (gem.body) {
        const iso3Match = gem.body.match(/,2,1,200,"([A-Z]{3})"/);
        if (iso3Match && iso3Match[1]) {
            gemLoc = ISO3_TO_ISO2[iso3Match[1]] || "";
        }
    }
    let ytLoc = "";
    if (yt.ok && yt.body) {
        const m = yt.body.match(/"gl"\s*:\s*"([A-Z]{2})"/i);
        if (m && m[1]) ytLoc = m[1].toUpperCase();
        else if (yt.body.includes("www.google.cn")) ytLoc = "CN";
    }
    const loc = gemLoc || ytLoc;
    const locHeader = getHeader(gem.headers, "location").toLowerCase();

    if (loc === "CN" || ytLoc === "CN" || locHeader.includes("google.cn")) {
        return formatLine("cn", "Gemini", "CN");
    }
    if (gem.status === 429 || locHeader.includes("/sorry/")) {
        return formatLine("risk", "Gemini", loc);
    }
    if (
        (loc && SANCTION_BLOCKED.has(loc)) ||
        gem.status === 403 ||
        gem.status === 451 ||
        /unsupported|unavailable|\/faq|support\.google\.com/.test(locHeader) ||
        /unsupported_country/i.test(gem.body)
    ) {
        return formatLine("region", "Gemini", loc);
    }
    if (isOkStatus(gem.status)) {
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
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
            }
        }),
        fetchUrl("https://www.instagram.com/", {
            headers: {
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Sec-Fetch-Dest": "document",
                "Sec-Fetch-Mode": "navigate",
                "Sec-Fetch-Site": "none"
            }
        })
    ]);
    if (!muse.ok && !meta.ok && !ig.ok) return formatLine("timeout", "Muse");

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

async function checkGrok() {
    const [tr, api] = await Promise.all([
        fetchUrl("https://grok.com/cdn-cgi/trace"),
        fetchUrl("https://api.x.ai/v1/models")
    ]);
    if (!api.ok) return formatLine("timeout", "Grok");

    const loc = parseTraceLoc(tr);
    if (loc === "CN") return formatLine("cn", "Grok", "CN");

    if (isCfChallenge(api) || api.status === 429) {
        return formatLine("risk", "Grok", loc);
    }
    if ((loc && SANCTION_BLOCKED.has(loc)) || api.status === 403 || api.status === 451) {
        return formatLine("region", "Grok", loc);
    }
    if (api.status === 200 || api.status === 400 || api.status === 401) {
        return formatLine("ok", "Grok", loc);
    }
    return formatLine("risk", "Grok", loc);
}

async function checkTraceAI(name, traceUrl, homeUrl, blockedSet) {
    const [tr, home] = await Promise.all([
        fetchUrl(traceUrl),
        fetchUrl(homeUrl, { redirection: false })
    ]);
    // 主站本身必须有响应，绝不因 trace 单独成功而误判可用
    if (!home.ok) return formatLine("timeout", name);

    const loc = parseTraceLoc(tr);
    if (loc === "CN") return formatLine("cn", name, "CN");

    const locHeader = getHeader(home.headers, "location").toLowerCase();
    if (
        (loc && blockedSet.has(loc)) ||
        home.status === 451 ||
        /unsupported|unavailable|blocked/.test(locHeader)
    ) {
        return formatLine("region", name, loc);
    }
    if (home.status === 403 || home.status === 429 || isCfChallenge(home)) {
        return formatLine("risk", name, loc);
    }
    if (isOkStatus(home.status)) {
        return formatLine("ok", name, loc);
    }
    return formatLine("risk", name, loc);
}

async function main() {
    const results = await Promise.all([
        checkChatGPT(),
        checkClaude(),
        checkGemini(),
        checkMuseAI(),
        checkGrok(),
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
