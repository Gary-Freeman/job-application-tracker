"""创建单独的求职工作区，不导入已有资料。"""
import argparse
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent

def initialize(target):
    root = target.expanduser().resolve()
    if root.is_relative_to(HERE.parent):
        raise SystemExit("请在 Skill 目录外创建私人工作区。")
    if root.exists():
        raise SystemExit("目标路径已存在，请直接使用已有工作区或指定新目录。")
    root.mkdir(mode=0o700, parents=True)
    (root / ".gitignore").write_text("*\n", encoding="utf-8")
    for name in ("00_主控与策略", "01_事实与素材", "02_简历版本", "04_正式投递", "05_笔试面试准备", "06_复盘与看板"):
        (root / name).mkdir()
    pool = root / "03_候选池"
    pool.mkdir()
    for name in ("company_details.py", "dashboard.py", "intake.py", "pool.py", "record_store.py",
                 "priority_rules.json", "requirements-dashboard.txt", "00_候选池说明.md"):
        shutil.copyfile(HERE / "pool" / name, pool / name)
    for name in ("companies", "openings", "roles"):
        data = {"records": {}}
        if name == "openings":
            statuses = ["关注", "待投递", "已投递", "测评", "面试", "Offer", "关闭"]
            data["schema"] = {"Status": {"options": [{"name": x} for x in statuses]}}
        (pool / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    docs = {
        "00_主控与策略/02_职位到简历版本映射.md": """# 求职目标与筛选策略

目标岗位、地点、入职时间和限制条件均待填写。用候选池 roles.json 维护分类映射。
按资格和地点、实际职责、个人意愿与准备成本、简历版本和语言的顺序筛选。

## 保存偏好

自动记录求职进展、个人事实、练习笔记均默认关闭。仅在本人明确开启相应项目后更新。
""",
        "01_事实与素材/01_个人经历素材库.md": """# 个人经历素材库

按经历整理，说明时间、本人动作、责任边界、可证实结果、来源和确认日期。
""",
        "02_简历版本/00_版本索引.md": """# 简历版本

下表为可替换的方向示例。仅在本人确认后登记实际文件和就绪状态。

| 版本 | 状态 | 语言和文件 |
| --- | --- | --- |
| R1 泛运营 | 未配置 | |
| R2 产品数据 | 未配置 | |
| R3 金融业务 | 未配置 | |
"""
    }
    for name, content in docs.items():
        (root / name).write_text(content, encoding="utf-8")
    print(root)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path, help="新目录路径")
    initialize(parser.parse_args().workspace)
