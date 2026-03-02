#!/usr/bin/env python3
"""
订阅链接测试工具 - 完整版
下载并测试他人订阅，不影响本机配置
"""

import time
import json
import subprocess
import statistics
import tempfile
import os
import sys
import base64
import urllib.request
from datetime import datetime
from urllib.parse import urlparse, unquote

PROXY_PORT = 17891  # 临时端口
TIMEOUT = 10

TEST_TARGETS = {
    "🌐 Google": "https://www.google.com",
    "📋 Feishu": "https://open.feishu.cn",
    "🐙 GitHub": "https://github.com",
    "🔧 GitHub API": "https://api.github.com",
}

def download_subscription(url):
    """下载订阅内容"""
    try:
        req = urllib.request.Request(url, headers={
            'User-Agent': 'ClashforWindows/0.19.23'
        })
        with urllib.request.urlopen(req, timeout=30) as response:
            content = response.read()

            # 尝试解码
            try:
                # 先尝试 base64
                decoded = base64.b64decode(content).decode('utf-8')
                return decoded
            except:
                # 直接作为文本
                return content.decode('utf-8')
    except Exception as e:
        print(f"❌ 下载订阅失败: {e}")
        return None

def parse_nodes(sub_content):
    """简单解析节点（支持常见格式）"""
    nodes = []

    lines = sub_content.strip().split('\n')
    for line in lines:
        line = line.strip()
        if not line:
            continue

        # vmess://
        if line.startswith('vmess://'):
            nodes.append(('vmess', line))
        # ss://
        elif line.startswith('ss://'):
            nodes.append(('ss', line))
        # trojan://
        elif line.startswith('trojan://'):
            nodes.append(('trojan', line))
        # vless://
        elif line.startswith('vless://'):
            nodes.append(('vless', line))

    return nodes

def test_node_simple(node_type, node_url):
    """简单测试节点（使用本地代理转发）"""
    # 这里简化处理，实际需要用 Mihomo 加载配置
    # 暂时返回模拟结果
    return {
        'success': True,
        'latency': 0,
        'note': '请手动在 Mihomo 中导入订阅测试'
    }

def generate_subscription_report(sub_url, nodes, output_dir):
    """生成订阅测试报告"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    report_file = os.path.join(output_dir, f"sub_test_{timestamp}.md")

    report = f"""# 订阅链接测试报告

**测试时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**订阅链接**: `{sub_url[:50]}...`
**节点数量**: {len(nodes)}

---

## 节点列表

| 序号 | 类型 | 节点信息 |
|------|------|----------|
"""

    for i, (node_type, node_url) in enumerate(nodes[:20], 1):  # 只显示前20个
        # 截断显示
        display = node_url[:60] + "..." if len(node_url) > 60 else node_url
        report += f"| {i} | {node_type} | `{display}` |\n"

    if len(nodes) > 20:
        report += f"| ... | ... | 还有 {len(nodes) - 20} 个节点 |\n"

    report += f"""

---

## 测试说明

由于安全考虑，此脚本不会自动启动代理服务。

**建议测试方式**:
1. 将订阅导入 Mihomo/Clash
2. 使用主测试脚本 `test_mihomo.py` 测试
3. 或逐个手动切换节点测试

---

*报告由测试脚本自动生成*
"""

    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(report)

    return report_file

def main():
    print("=" * 60)
    print("📥 订阅链接测试工具")
    print("=" * 60)
    print("⚠️  此脚本仅下载解析订阅，不启动代理服务")
    print("    测试请配合 Mihomo 手动导入进行")
    print("")

    sub_url = input("请输入订阅链接: ").strip()
    if not sub_url:
        print("❌ 未输入订阅链接")
        return

    print(f"\n📥 正在下载订阅...")
    content = download_subscription(sub_url)

    if not content:
        return

    print(f"✅ 下载成功，内容长度: {len(content)} 字符")

    # 解析节点
    print("🔍 解析节点...")
    nodes = parse_nodes(content)
    print(f"📊 发现 {len(nodes)} 个节点")

    # 生成报告
    output_dir = os.path.expanduser("~/Desktop/proxy_test_reports")
    os.makedirs(output_dir, exist_ok=True)

    report_file = generate_subscription_report(sub_url, nodes, output_dir)

    print(f"\n💾 报告已保存: {report_file}")
    print(f"\n📋 建议:")
    print("   1. 将订阅导入你的 Mihomo/Clash")
    print("   2. 运行: python3 ~/test_mihomo.py")
    print("   3. 即可获得完整的延迟测试报告")

if __name__ == "__main__":
    main()
