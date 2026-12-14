#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Wang47 仓库编译与维护控制器
支持 --action build-all 触发全量本地编译与双端交付校验；
自定义分流请直接维护 rule/QuantumultX/*.list，Custom.list 独立管理已退役。
"""

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "Scripts"))

import sync_all  # noqa: E402

QX_RULE_DIR = REPO_ROOT / "rule" / "QuantumultX"
README_FILE = REPO_ROOT / "README.md"


class RuleManager:
    def __init__(self):
        QX_RULE_DIR.mkdir(parents=True, exist_ok=True)
        # 清理可能残留的已退役 Custom.list
        legacy_custom = QX_RULE_DIR / "Custom.list"
        if legacy_custom.exists():
            legacy_custom.unlink()

    def _refresh_qx_outputs(self):
        changed = False
        _, all_changed = sync_all.build_all_list()
        changed = changed or all_changed
        changed = sync_all.assemble_quantumultx_conf() or changed
        _, sr_all_changed = sync_all.convert_qx_rules_to_shadowrocket()
        changed = changed or sr_all_changed
        changed = sync_all.assemble_shadowrocket_conf() or changed
        sync_all.validate_deliverables()
        sync_all.update_readme_markdown(force_time_update=changed)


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
    else:
        print("ℹ️ Custom.list 自定义规则已退役，请直接编辑 rule/QuantumultX/*.list 后执行 --action build-all。")
        sys.exit(0)


if __name__ == "__main__":
    main()
