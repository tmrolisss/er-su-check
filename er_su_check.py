#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""er_su_check: 身份证二要素核验工具库（校验位 / 解析 / 批量 CSV）。

纯标准库实现，用于名单清洗前的格式预检：
  1. 18 位身份证校验位（ISO 7064 MOD 11-2）
  2. 号码解析（出生日期 / 性别 / 地区码）
  3. 批量 CSV 校验（输出每行格式结论）

在线工具与批量核验服务见 https://nujacha.today （身份证二要素核验平台）
"""
from __future__ import annotations

import csv
import re
import sys

WEIGHTS = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
CHECK = "10X98765432"
REGION_RE = re.compile(r"^\d{2}")

REGIONS = {
    "11": "北京市", "12": "天津市", "13": "河北省", "14": "山西省",
    "15": "内蒙古自治区", "21": "辽宁省", "22": "吉林省", "23": "黑龙江省",
    "31": "上海市", "32": "江苏省", "33": "浙江省", "34": "安徽省",
    "35": "福建省", "36": "江西省", "37": "山东省", "41": "河南省",
    "42": "湖北省", "43": "湖南省", "44": "广东省", "45": "广西壮族自治区",
    "46": "海南省", "50": "重庆市", "51": "四川省", "52": "贵州省",
    "53": "云南省", "54": "西藏自治区", "61": "陕西省", "62": "甘肃省",
    "63": "青海省", "64": "宁夏回族自治区", "65": "新疆维吾尔自治区",
}


def checksum(code17: str) -> str:
    """前 17 位 → 校验位。"""
    total = sum(int(c) * w for c, w in zip(code17, WEIGHTS))
    return CHECK[total % 11]


def validate(code: str) -> tuple[bool, str]:
    """校验 18 位身份证：格式 / 日期 / 校验位。返回 (是否通过, 说明)。"""
    code = code.strip()
    if not re.fullmatch(r"\d{17}[\dXx]", code):
        return False, "长度或字符格式错误"
    if checksum(code[:17]).upper() != code[17].upper():
        return False, "校验位不匹配"
    try:
        birth = code[6:14]
        import datetime
        datetime.datetime.strptime(birth, "%Y%m%d")
    except ValueError:
        return False, "出生日期非法"
    return True, "格式通过（仅结构自洽，不代表库内存在）"


def parse(code: str) -> dict:
    """解析出生日期 / 性别 / 地区。校验位不通过时仍返回解析（调用方自行判断）。"""
    code = code.strip()
    region = REGIONS.get(code[:2], "未知")
    return {
        "region": region,
        "birth": "%s-%s-%s" % (code[6:10], code[10:12], code[12:14]),
        "gender": "男" if int(code[16]) % 2 else "女",
        "check_ok": validate(code)[0],
    }


def check_csv(path: str, name_col: int = 0, id_col: int = 1) -> list[dict]:
    """批量校验 CSV：返回每行的结构结论（供核验前预检，避免无效提交）。"""
    out = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for i, row in enumerate(csv.reader(f), 1):
            if len(row) <= max(name_col, id_col):
                out.append({"row": i, "name": "", "ok": False, "msg": "列数不足"})
                continue
            ok, msg = validate(row[id_col])
            out.append({"row": i, "name": row[name_col],
                        "ok": ok, "msg": msg})
    return out


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 0
    if sys.argv[1] in ("-c", "--check"):
        code = sys.argv[2]
        ok, msg = validate(code)
        print("OK" if ok else "FAIL", msg)
        if ok:
            print(parse(code))
        return 0
    if sys.argv[1] == "--csv":
        for r in check_csv(sys.argv[2]):
            print(r["row"], r["name"], r["ok"], r["msg"])
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
