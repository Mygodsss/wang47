#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Wang47 仓库自定义规则管理与快速编译控制器 (Quantumult X 专享升级版)
保障 CLI 接口向下完全兼容 (--action build-all / rule-add / rule-del / rule-list)
严禁覆写破坏 README.md 排版，自动联动刷新 all.list 与 Profiles/QuantumultX.conf
"""

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "Scripts"))

import sync_all  # noqa: E402

QX_RULE_DIR = REPO_ROOT / "rule" / "QuantumultX"
README_FILE = REPO_ROOT / "README.md"

ALLOWED_TYPES = {
    "HOST", "HOST-SUFFIX", "HOST-KEYWORD", "HOST-WILDCARD",
    "IP-CIDR", "IP-CIDR6", "IP-ASN", "USER-AGENT"
}

TYPE_ALIASES = {
    "DOMAIN": "HOST",
    "DOMAIN-SUFFIX": "HOST-SUFFIX",
    "DOMAIN-KEYWORD": "HOST-KEYWORD",
}


class RuleManager:
    def __init__(self):
        QX_RULE_DIR.mkdir(parents=True, exist_ok=True)
        self.custom_qx = QX_RULE_DIR / "Custom.list"

    def _ensure_custom_file(self):
        if not self.custom_qx.exists():
            self.custom_qx.write_text(
                "# Custom Quantumult X Rules\n# tag: 🌐 个人私有自定义规则\n# policy: 全球代理\n# Format: TYPE,VALUE,POLICY\n\n",
                encoding="utf-8"
            )

    def parse_rule_line(self, line: str):
        clean = line.strip()
        if not clean or clean.startswith(("#", ";")):
            return None
        parts = [p.strip() for p in clean.split(",") if p.strip()]
        if len(parts) < 2:
            return None
        raw_type = parts[0].upper()
        rtype = TYPE_ALIASES.get(raw_type, raw_type)
        if rtype not in ALLOWED_TYPES:
            raise ValueError(f"非法规则类型: `{raw_type}`")
        rval = parts[1].lower() if "IP" not in rtype else parts[1]
        defined_policies = sync_all.parse_defined_qx_policies(str(REPO_ROOT / "Profiles" / "QuantumultX.conf"))
        policy_lookup = {p.lower(): p for p in defined_policies}

        raw_pol = parts[2] if len(parts) >= 3 else "全球代理"
        policy = policy_lookup.get(raw_pol.lower(), "全球代理" if raw_pol.upper() == "PROXY" else raw_pol)
        return {"type": rtype, "val": rval, "policy": policy, "raw": f"{rtype},{rval},{policy}"}

    def add_custom_rule(self, raw_str: str):
        self._ensure_custom_file()
        parsed = self.parse_rule_line(raw_str)
        if not parsed:
            return False, "❌ 无法解析该规则内容，请检查语法格式。"

        raw_lines = self.custom_qx.read_text(encoding="utf-8").splitlines()
        header_lines = [l for l in raw_lines if l.strip().startswith("#")]
        if not header_lines:
            header_lines = ["# Custom Quantumult X Rules", "# tag: 🌐 个人私有自定义规则", "# policy: 自动选择"]

        existing_rules = []
        for l in raw_lines:
            if l.strip() and not l.strip().startswith("#"):
                try:
                    p = self.parse_rule_line(l)
                    if p:
                        existing_rules.append(p)
                except Exception:
                    pass

        for r in existing_rules:
            if r["type"] == parsed["type"] and r["val"].lower() == parsed["val"].lower():
                return False, f"⚠️ 规则已存在: `{r['raw']}`"

        out_lines = header_lines + [""] + [r["raw"] for r in existing_rules] + [parsed["raw"]]
        self.custom_qx.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
        self._refresh_qx_outputs()
        return True, f"✅ 成功写入自定义规则并联动刷新 QX 配置: `{parsed['raw']}`"

    def del_custom_rule(self, raw_str: str):
        if not self.custom_qx.exists():
            return False, "⚠️ 自定义规则库当前为空。"
        target = raw_str.strip().lower()
        raw_lines = self.custom_qx.read_text(encoding="utf-8").splitlines()
        new_lines, deleted = [], []

        for line in raw_lines:
            s = line.strip()
            if not s or s.startswith("#"):
                new_lines.append(line)
                continue
            try:
                parsed = self.parse_rule_line(s)
            except Exception:
                new_lines.append(line)
                continue
            if not parsed:
                continue
            if target == s.lower() or target == parsed["val"].lower():
                deleted.append(parsed["raw"])
            else:
                new_lines.append(parsed["raw"])

        if not deleted:
            return False, f"⚠️ 未找到匹配的规则: `{raw_str}`"

        self.custom_qx.write_text("\n".join(new_lines).rstrip() + "\n", encoding="utf-8")
        self._refresh_qx_outputs()
        return True, f"🗑 已成功移除 {len(deleted)} 条规则: {', '.join([f'`{d}`' for d in deleted])}"

    def list_custom_rules(self):
        if not self.custom_qx.exists():
            return "📝 自定义规则库当前为空。"
        lines = [
            l.strip() for l in self.custom_qx.read_text(encoding="utf-8").splitlines()
            if l.strip() and not l.strip().startswith("#")
        ]
        if not lines:
            return "📝 自定义规则库当前为空。"
        return f"📋 *自定义规则清单 ({len(lines)} 条)*:\n" + "\n".join([f"• `{l}`" for l in lines])

    def _refresh_qx_outputs(self):
        sync_all.build_all_list()
        sync_all.assemble_quantumultx_conf()
        sync_all.convert_qx_rules_to_shadowrocket()
        sync_all.assemble_shadowrocket_conf()
        sync_all.validate_deliverables()


class ReadmeEngine:
    def verify_tracker_only(self):
        """只读探针保护：确保末尾带有统计探针"""
        if not README_FILE.exists():
            return
        content = README_FILE.read_text(encoding="utf-8")
        if "tracker.png" not in content:
            with open(README_FILE, "a", encoding="utf-8") as f:
                f.write('\n\n<img src="https://tg-bot-controller.mygods.workers.dev/tracker.png" width="0" height="0" style="display:none;" />\n')
        print("  ↳ README.md 探针核验完成。")


class MasterController:
    def __init__(self):
        self.rules = RuleManager()
        self.readme = ReadmeEngine()

    def build_all(self):
        self.rules._refresh_qx_outputs()
        self.readme.verify_tracker_only()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--action", required=True, choices=["build-all", "rule-add", "rule-del", "rule-list"])
    parser.add_argument("--payload", default="")
    args = parser.parse_args()

    ctl = MasterController()
    if args.action == "build-all":
        ctl.build_all()
    elif args.action == "rule-add":
        ok, msg = ctl.rules.add_custom_rule(args.payload)
        print(msg)
        sys.exit(0 if ok else 2)
    elif args.action == "rule-del":
        ok, msg = ctl.rules.del_custom_rule(args.payload)
        print(msg)
        sys.exit(0 if ok else 2)
    elif args.action == "rule-list":
        print(ctl.rules.list_custom_rules())


if __name__ == "__main__":
    main()
