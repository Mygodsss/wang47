/**
 * 全球 11 大主流 Web3 交易所真实 API 可用性并发深度体检 (绑定选中节点)
 */
const targetPolicy = (typeof $environment !== "undefined")
    ? ($environment.params || $environment.executeNode || "")
    : "";

const $ = {
    get: (url, cb) => {
        const opt = {
            url: url,
            timeout: 4.5,
            opts: targetPolicy ? { policy: targetPolicy } : {}
        };
        if (typeof $task !== "undefined") {
            $task.fetch(opt).then(r => cb(null, r, r.body), e => cb(e, null, null));
        } else if (typeof $httpClient !== "undefined") {
            const hcOpt = { url: url, timeout: 4.5 };
            if (targetPolicy) hcOpt.policy = targetPolicy;
            $httpClient.get(hcOpt, cb);
        }
    },
    done: (obj) => $done(obj)
};

const exchanges = [
    { name: "币安 Binance", url: "https://api.binance.com/api/v3/time" },
    { name: "欧易 OKX    ", url: "https://www.okx.com/api/v5/public/time" },
    { name: "Bybit 交易所", url: "https://api.bybit.com/v5/market/time" },
    { name: "Coinbase    ", url: "https://api.coinbase.com/v2/time" },
    { name: "Kraken 海妖 ", url: "https://api.kraken.com/0/public/Time" },
    { name: "Gate.io 芝麻", url: "https://api.gateio.ws/api/v4/spot/currencies/BTC" },
    { name: "Bitget 交易所", url: "https://api.bitget.com/api/v2/spot/public/time" },
    { name: "KuCoin 库币 ", url: "https://api.kucoin.com/api/v1/timestamp" },
    { name: "MEXC 抹茶   ", url: "https://api.mexc.com/api/v3/time" },
    { name: "HTX 火币    ", url: "https://api.huobi.pro/v1/common/timestamp" },
    { name: "BingX 交易所", url: "https://open-api.bingx.com/openApi/spot/v1/server/time" }
];

const results = new Array(exchanges.length);
let completed = 0;

exchanges.forEach((item, index) => {
    $.get(item.url, (err, resp) => {
        const label = item.name.trim();
        if (!err && resp) {
            const code = resp.statusCode || resp.status || 0;
            if (code === 200) {
                results[index] = `🪙 ${label}：🟢 畅通`;
            } else if (code === 451 || code === 403) {
                results[index] = `🪙 ${label}：🔴 地区限制 (${code})`;
            } else {
                results[index] = `🪙 ${label}：⚠️ 状态异常 (${code})`;
            }
        } else {
            results[index] = `🪙 ${label}：⚠️ 连接超时`;
        }
        completed++;
        if (completed === exchanges.length) {
            const header = targetPolicy ? `📍 检测节点/策略：${targetPolicy}\n────────────────────\n` : "";
            const message = header + results.join("\n");
            $.done({
                title: "🪙 交易所连通性与合规排查",
                message: message,
                content: message
            });
        }
    });
});
