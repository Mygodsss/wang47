/**
 * Quantumult X 全球流媒体解锁并发诊断 (Netflix · YouTube · Disney+ · TikTok · DAZN · Paramount+)
 */
const targetPolicy = (typeof $environment !== "undefined")
    ? ($environment.params || $environment.executeNode || "")
    : "";

const UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36";

function getFlag(code) {
    if (!code || code.length !== 2) return "🌐";
    const upper = code.toUpperCase() === "UK" ? "GB" : code.toUpperCase();
    return String.fromCodePoint(...upper.split("").map(c => 127397 + c.charCodeAt(0)));
}

function getHeader(headers, name) {
    if (!headers) return "";
    const target = name.toLowerCase();
    for (const k of Object.keys(headers)) {
        if (k.toLowerCase() === target) return String(headers[k] || "");
    }
    return "";
}

function fetchUrl(url, { method = "GET", headers = {}, body = undefined, timeout = 6, extraOpts = {} } = {}) {
    return new Promise(resolve => {
        const reqHeaders = { "User-Agent": UA, ...headers };
        const opts = Object.assign(targetPolicy ? { policy: targetPolicy } : {}, extraOpts);
        if (typeof $task !== "undefined") {
            const req = { url, method, headers: reqHeaders, timeout, opts };
            if (body !== undefined) req.body = body;
            $task.fetch(req).then(
                r => resolve({ ok: true, status: r.statusCode, headers: r.headers || {}, body: r.body || "" }),
                () => resolve({ ok: false, status: 0, headers: {}, body: "" })
            );
        } else if (typeof $httpClient !== "undefined") {
            const req = { url, headers: reqHeaders, timeout };
            if (targetPolicy) req.policy = targetPolicy;
            if (extraOpts.redirection === false) req["auto-redirect"] = false;
            if (body !== undefined) req.body = body;
            const fn = method.toUpperCase() === "POST" ? $httpClient.post : $httpClient.get;
            fn.call($httpClient, req, (err, resp, respBody) => {
                if (err || !resp) resolve({ ok: false, status: 0, headers: {}, body: "" });
                else resolve({ ok: true, status: resp.status || resp.statusCode || 0, headers: resp.headers || {}, body: respBody || "" });
            });
        } else {
            resolve({ ok: false, status: 0, headers: {}, body: "" });
        }
    });
}

async function checkNetflix() {
    const r = await fetchUrl("https://www.netflix.com/title/81280792", { timeout: 6 });
    if (!r.ok) return "🍿 Netflix：⚠️ 检测超时";
    if (r.status === 403) return "🍿 Netflix：🔴 未支持";
    if (r.status === 404) return "🍿 Netflix：🟡 仅自制剧";
    if (r.status === 200) {
        const origUrl = getHeader(r.headers, "x-originating-url");
        let seg = origUrl ? (origUrl.split("/")[3] || "") : "";
        let region = seg.split("-")[0];
        if (!region || region === "title" || region.length !== 2) region = "US";
        return `🍿 Netflix：🟢 完整解锁 (${getFlag(region)} ${region.toUpperCase()})`;
    }
    return `🍿 Netflix：⚠️ 状态异常 (${r.status})`;
}

async function checkYouTube() {
    const r = await fetchUrl("https://www.youtube.com/premium", { timeout: 5 });
    if (!r.ok) return "🎬 YouTube：⚠️ 检测超时";
    if (r.status !== 200) return `🎬 YouTube：⚠️ 状态异常 (${r.status})`;
    if (r.body.includes("Premium is not available in your country")) {
        return "🎬 YouTube：🔴 不支持 Premium";
    }
    const m = r.body.match(/"gl"\s*:\s*"([A-Z]{2})"/i);
    if (m && m[1]) {
        const region = m[1].toUpperCase();
        return `🎬 YouTube：🟢 支持 Premium (${getFlag(region)} ${region})`;
    }
    if (r.body.includes("www.google.cn")) {
        return "🎬 YouTube：🔴 地区受限 (CN)";
    }
    return "🎬 YouTube：🟢 支持 Premium (🌐 US)";
}

async function checkDisneyPlus() {
    const [home, gql] = await Promise.all([
        fetchUrl("https://www.disneyplus.com/", { headers: { "Accept-Language": "en" }, timeout: 6 }),
        fetchUrl("https://disney.api.edge.bamgrid.com/graph/v1/device/graphql", {
            method: "POST",
            timeout: 6,
            headers: {
                "Accept-Language": "en",
                "Authorization": "ZGlzbmV5JmJyb3dzZXImMS4wLjA.Cu56AgSfBTDag5NiRA81oLHkDZfu5L3CKadnefEAY84",
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                query: "mutation registerDevice($input: RegisterDeviceInput!) { registerDevice(registerDevice: $input) { grant { grantType assertion } } }",
                variables: {
                    input: {
                        applicationRuntime: "chrome",
                        attributes: {
                            browserName: "chrome",
                            browserVersion: "124.0.0.0",
                            manufacturer: "apple",
                            model: null,
                            operatingSystem: "macintosh",
                            operatingSystemVersion: "10.15.7",
                            osDeviceIds: []
                        },
                        deviceFamily: "browser",
                        deviceLanguage: "en",
                        deviceProfile: "macosx"
                    }
                }
            })
        })
    ]);

    if (!home.ok && !gql.ok) return "🏰 Disney+：⚠️ 检测超时";
    if (home.ok && (home.status === 403 || home.body.includes("not available in your region"))) {
        return "🏰 Disney+：🔴 未支持";
    }
    if (gql.ok && gql.status === 200 && gql.body) {
        try {
            const data = JSON.parse(gql.body);
            const session = data?.extensions?.sdk?.session;
            if (session) {
                const region = String(session.location?.countryCode || "").toUpperCase();
                const flag = getFlag(region);
                if (session.inSupportedLocation === false || session.inSupportedLocation === "false") {
                    return region ? `🏰 Disney+：🟡 即将上线 (${flag} ${region})` : "🏰 Disney+：🟡 即将上线";
                }
                return region ? `🏰 Disney+：🟢 解锁 (${flag} ${region})` : "🏰 Disney+：🟢 解锁";
            }
        } catch (e) {
            // 忽略 JSON 解析异常，回退首页状态判定
        }
    }
    if (gql.ok && gql.status === 403) return "🏰 Disney+：🔴 未支持";
    if (home.ok && home.status === 200) return "🏰 Disney+：🟢 可访问";
    return "🏰 Disney+：⚠️ 检测异常";
}

async function checkTikTok() {
    const r = await fetchUrl("https://www.tiktok.com/", { timeout: 5 });
    if (!r.ok) return "🎵 TikTok：⚠️ 检测超时";
    if (r.status === 403 || r.status === 451) return `🎵 TikTok：🔴 地区拦截 (${r.status})`;
    if (r.status >= 200 && r.status < 400) {
        const m = r.body.match(/"region"\s*:\s*"([A-Z]{2})"/i);
        if (m && m[1]) {
            const region = m[1].toUpperCase();
            return `🎵 TikTok：🟢 畅通 (${getFlag(region)} ${region})`;
        }
        return "🎵 TikTok：🟢 畅通";
    }
    return `🎵 TikTok：⚠️ 状态异常 (${r.status})`;
}

async function checkDazn() {
    const r = await fetchUrl("https://startup.core.indazn.com/misl/v5/Startup", {
        method: "POST",
        timeout: 5,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            LandingPageKey: "generic",
            Platform: "web",
            PlatformAttributes: {},
            Manufacturer: "",
            PromoCode: "",
            Version: "2"
        })
    });
    if (!r.ok) return "🥊 DAZN：⚠️ 检测超时";
    if (r.status !== 200) return "🥊 DAZN：🔴 未支持";
    const m = r.body.match(/"GeolocatedCountry"\s*:\s*"([A-Z]{2})"/i);
    if (m && m[1]) {
        const region = m[1].toUpperCase();
        return `🥊 DAZN：🟢 解锁 (${getFlag(region)} ${region})`;
    }
    return "🥊 DAZN：🔴 未支持";
}

async function checkParamount() {
    const r = await fetchUrl("https://www.paramountplus.com/", { timeout: 5, extraOpts: { redirection: false } });
    if (!r.ok) return "⛰️ Paramount+：⚠️ 检测超时";
    if (r.status === 200) return "⛰️ Paramount+：🟢 支持";
    if (r.status === 302 || r.status === 403) return "⛰️ Paramount+：🔴 未支持";
    return `⛰️ Paramount+：⚠️ 状态异常 (${r.status})`;
}

async function main() {
    const results = await Promise.all([
        checkNetflix(),
        checkYouTube(),
        checkDisneyPlus(),
        checkTikTok(),
        checkDazn(),
        checkParamount()
    ]);

    const nodeTag = targetPolicy ? `📍 检测节点/策略：${targetPolicy}` : "📍 检测路径：当前默认路由";
    const message = [nodeTag, "────────────────────", ...results].join("\n");
    $done({
        title: "🎬 全球流媒体解锁诊断",
        message: message,
        content: message
    });
}

main();
