#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
国务院法定节假日配置下载器
自动从 holiday-cn 项目获取最近3年的节假日数据，转换为本地配置格式。
数据来源：NateScarlet/holiday-cn（基于国务院官方通知整理）
"""

import json
import sys
import urllib.request
from datetime import datetime

# 修复 Windows 终端中文显示问题
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")

BASE_URL = "https://cdn.jsdelivr.net/gh/NateScarlet/holiday-cn@master/{year}.json"


def fetch_year(year):
    """获取指定年份的节假日数据"""
    url = BASE_URL.format(year=year)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print(f"  × {year}年数据获取失败: {e}")
        return None


def convert(data_list):
    """将原始数据转换为 holidays + workdays 格式"""
    holidays = []
    workdays = []

    for data in data_list:
        if not data:
            continue
        for day in data.get("days", []):
            date_str = day["date"]
            if day.get("isOffDay", False):
                holidays.append(date_str)
            else:
                workdays.append(date_str)

    # 去重并排序
    return sorted(set(holidays)), sorted(set(workdays))


def main():
    current_year = datetime.now().year
    # 默认下载当前年份及前后各一年（共3年）
    years = [current_year - 1, current_year, current_year + 1]

    print("=" * 50)
    print("国务院法定节假日配置下载器")
    print("=" * 50)
    print(f"当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"计划获取年份: {', '.join(map(str, years))}\n")

    data_list = []
    for year in years:
        print(f"正在获取 {year} 年数据...")
        data = fetch_year(year)
        if data:
            days = data.get("days", [])
            papers = data.get("papers", [])
            if not days:
                print(f"  ⚠ 数据源存在但暂无具体安排（国务院尚未发布 {year} 年放假通知）")
                continue
            source = papers[0] if papers else "未知"
            print(f"  ✓ 成功获取，来源: {source}")
            data_list.append(data)

    if not data_list:
        print("\n错误: 未能获取任何年份的数据，请检查网络连接。")
        return

    holidays, workdays = convert(data_list)

    result = {
        "holidays": holidays,
        "workdays": workdays,
    }

    filename = "holiday_config.json"
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    success_years = [d["year"] for d in data_list if d]
    print(f"\n{'=' * 50}")
    print(f"✅ 配置已成功保存到 {filename}")
    print(f"   覆盖年份: {success_years}")
    print(f"   节假日天数: {len(holidays)}")
    print(f"   调休上班天数: {len(workdays)}")
    print(f"{'=' * 50}")


if __name__ == "__main__":
    main()
