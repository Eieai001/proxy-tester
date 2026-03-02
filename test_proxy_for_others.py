#!/usr/bin/env python3
"""
代理线路测试工具 - 帮测版
测试他人订阅链接，不影响本机配置
"""

import time
import json
import subprocess
import statistics
import tempfile
import os
import sys
from datetime import datetime
from urllib.parse import urlparse

PROXY_PORT = 17890  # 使用临时端口，避免冲突
TIMEOUT = 10

TEST_TARGETS = {
    "🌐 Google": "https://www.google.com",
    "📋 Feishu": "https://open.feishu.cn",
    "🐙 GitHub": "https://github.com",
    "🔧 GitHub API": "https://api.github.com",
    "🔍 Tavily": "https://api.tavily.com",
    "📺 YouTube": "https://www.youtube.com",
    "📦 npmjs": "https://registry.npmjs.org",
    "🎬 Netflix": "https://www.netflix.com",
}

def test_with_curl(url, proxy, timeout=TIMEOUT):
    """使用curl测试"""
    cmd = [
        "curl", "-s", "--max-time", str(timeout),
        "-x", proxy,
        "-w", "\n%{http_code}\n%{time_total}",
        "-o", "/dev/null",
        "-L",
        url
    ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout+2)
        lines = result.stdout.strip().split('\n')

        if len(lines) >= 2:
            http_code = lines[-2]
            time_total = float(lines[-1])
            success = http_code.startswith(('2', '3'))

            return {
                'success': success,
                'code': http_code,
                'time_ms': round(time_total * 1000, 2)
            }
    except:
        pass

    return {'success': False, 'code': 'ERROR', 'time_ms': 0}

def test_single_node(node_info, proxy_url):
    """测试单个节点"""
    results = {}

    for name, url in TEST_TARGETS.items():
        result = test_with_curl(url, proxy_url)
        results[name] = result
        time.sleep(0.2)

    return results

def generate_report(node_name, results, output_dir):
    """生成测试报告"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    report_file = os.path.join(output_dir, f"test_report_{node_name}_{timestamp}.md")

    # 统计
    total = len(results)
    success = sum(1 for r in results.values() if r['success'])
    success_rate = round(success / total * 100, 1) if total > 0 else 0

    latencies = [r['time_ms'] for r in results.values() if r['success'] and r['time_ms'] > 0]
    avg_latency = round(statistics.mean(latencies), 2) if latencies else 0

    # 生成报告
    report = f"""# 代理节点测试报告

**测试时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**节点名称**: {node_name}
**测试端口**: {PROXY_PORT}

---

## 测试结果汇总

| 指标 | 结果 |
|------|------|
| 可用率 | {success}/{total} ({success_rate}%) |
| 平均延迟 | {avg_latency}ms |

## 详细结果

| 网站 | 状态 | 延迟 | HTTP |
|------|------|------|------|
"""

    for name, result in results.items():
        status = "✅" if result['success'] else "❌"
        latency = f"{result['time_ms']}ms" if result['success'] else "-"
        code = result['code']
        report += f"| {name} | {status} | {latency} | {code} |\n"

    report += f"""

---

*报告由测试脚本自动生成*
"""

    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(report)

    return report_file, success_rate, avg_latency

def main():
    print("=" * 60)
    print("🔍 代理节点测试工具 - 帮测版")
    print("=" * 60)
    print(f"⏰ 时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("⚠️  此脚本测试单个节点，不影响本机 Mihomo 配置")
    print("")

    # 询问节点信息
    print("请输入节点信息（支持多种格式）:")
    print("格式1: 域名:端口")
    print("格式2: 完整 URL")
    print("格式3: 节点名称（用于报告）")
    print("")

    node_input = input("节点地址: ").strip()
    if not node_input:
        print("❌ 未输入节点地址")
        return

    node_name = input("节点名称(可选): ").strip() or f"node_{int(time.time())}"

    # 解析节点信息
    if "://" not in node_input:
        # 简单格式：域名:端口
        proxy_url = f"http://{node_input}"
    else:
        proxy_url = node_input

    print(f"\n🧪 开始测试节点: {node_name}")
    print(f"   代理地址: {proxy_url}")
    print("")

    # 测试连通性
    print("📊 测试中...")
    results = test_single_node(node_name, proxy_url)

    # 生成报告
    output_dir = os.path.expanduser("~/Desktop/proxy_test_reports")
    os.makedirs(output_dir, exist_ok=True)

    report_file, success_rate, avg_latency = generate_report(node_name, results, output_dir)

    # 打印结果
    print("\n" + "=" * 60)
    print("📈 测试结果")
    print("=" * 60)
    print(f"节点: {node_name}")
    print(f"可用率: {success_rate}%")
    print(f"平均延迟: {avg_latency}ms")
    print("")

    for name, result in results.items():
        status = "✅" if result['success'] else "❌"
        latency = f"{result['time_ms']}ms" if result['success'] else "失败"
        print(f"{status} {name:15} {latency}")

    print(f"\n💾 报告已保存: {report_file}")

if __name__ == "__main__":
    main()
