#!/usr/bin/env python3
"""
Mihomo 线路综合测试脚本 v2.0
测试: 连通性、延迟、丢包率
"""
import time
import json
import subprocess
import statistics
from datetime import datetime

PROXY = "http://127.0.0.1:7890"
TIMEOUT = 8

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

def curl_test(url, timeout=TIMEOUT):
    """执行curl测试"""
    cmd = [
        "curl", "-s", "--max-time", str(timeout),
        "-x", PROXY,
        "-w", "\n%{http_code}\n%{time_total}",
        "-o", "/dev/null",
        "-L",  # 跟随重定向
        url
    ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout+2)
        lines = result.stdout.strip().split('\n')

        if len(lines) >= 2:
            http_code = lines[-2]
            time_total = float(lines[-1])

            # 2xx 和 3xx 都算成功
            success = http_code.startswith(('2', '3'))

            return {
                'success': success,
                'code': http_code,
                'time_ms': round(time_total * 1000, 2)
            }
    except Exception as e:
        pass

    return {'success': False, 'code': 'ERROR', 'time_ms': 0}

def test_with_retry(name, url, retries=3):
    """多次测试取平均值"""
    times = []
    last_code = 'ERROR'

    for i in range(retries):
        result = curl_test(url)
        if result['success']:
            times.append(result['time_ms'])
            last_code = result['code']
        else:
            last_code = result['code']

        if i < retries - 1:
            time.sleep(0.5)

    if times:
        return {
            'success': True,
            'code': last_code,
            'avg_ms': round(statistics.mean(times), 2),
            'min_ms': round(min(times), 2),
            'max_ms': round(max(times), 2),
            'loss': round((1 - len(times) / retries) * 100, 1)
        }

    return {
        'success': False,
        'code': last_code,
        'avg_ms': 0,
        'min_ms': 0,
        'max_ms': 0,
        'loss': 100
    }

def get_speed_test():
    """简单速度测试"""
    # 使用 GitHub 的 release 文件作为测试
    url = "https://github.com/AaronFeng753/Waifu2x-Extension-GUI/releases/download/v2.21.12/Waifu2x-Extension-GUI-v2.21.12-Portable.7z"

    cmd = [
        "curl", "-s", "--max-time", "15",
        "-x", PROXY,
        "-o", "/dev/null",
        "-w", "%{speed_download}",
        url
    ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=16)
        speed = float(result.stdout.strip())
        # 转换为 MB/s
        speed_mbps = round(speed / 1024 / 1024, 2)
        return speed_mbps
    except:
        return None

def main():
    print("=" * 60)
    print("🚀 Mihomo 线路综合测试")
    print("=" * 60)
    print(f"⏰ 时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🔌 代理: {PROXY}")
    print(f"🎯 目标: {len(TEST_TARGETS)} 个网站")
    print("")

    results = {}

    # 连通性和延迟测试
    print("📊 正在测试连通性和延迟...")
    print("-" * 60)

    for name, url in TEST_TARGETS.items():
        print(f"  测试 {name}...", end=" ", flush=True)
        result = test_with_retry(name, url)
        results[name] = result

        if result['success']:
            status = "✅"
            info = f"{result['avg_ms']}ms (min:{result['min_ms']}, max:{result['max_ms']}, 丢包:{result['loss']}%)"
        else:
            status = "❌"
            info = f"失败 (HTTP {result['code']})"

        print(f"{status} {info}")
        time.sleep(0.3)

    # 速度测试（可选）
    print("")
    print("⚡ 正在测试下载速度...")
    print("-" * 60)
    speed = get_speed_test()
    if speed:
        print(f"✅ 下载速度: {speed} MB/s")
        results['_speed_test'] = {'speed_mbps': speed}
    else:
        print("⚠️ 速度测试失败或超时")
        results['_speed_test'] = {'speed_mbps': None}

    # 统计
    print("")
    print("📈 统计汇总")
    print("=" * 60)

    total = len([r for r in results.values() if not r.get('_meta')])
    success = sum(1 for r in results.values() if r.get('success'))

    print(f"总测试数: {total}")
    print(f"成功: {success}")
    print(f"失败: {total - success}")
    print(f"可用率: {round(success/total*100, 1)}%")

    # 延迟统计（仅成功的）
    latencies = [r['avg_ms'] for r in results.values() if r.get('success') and 'avg_ms' in r]
    if latencies:
        print(f"平均延迟: {round(statistics.mean(latencies), 2)}ms")
        print(f"最佳延迟: {round(min(latencies), 2)}ms")
        print(f"最差延迟: {round(max(latencies), 2)}ms")

    # 保存报告
    report = {
        'timestamp': datetime.now().isoformat(),
        'proxy': PROXY,
        'summary': {
            'total': total,
            'success': success,
            'success_rate': round(success/total*100, 1),
            'avg_latency': round(statistics.mean(latencies), 2) if latencies else None,
        },
        'details': results
    }

    report_file = '/tmp/mihomo_test_report.json'
    with open(report_file, 'w') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print(f"\n💾 详细报告已保存: {report_file}")

    return report

if __name__ == "__main__":
    main()
