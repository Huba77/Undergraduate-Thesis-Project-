#!/usr/bin/env python3
"""
独立性能测试脚本 - 快速对比优化前后性能
无需运行完整实验流程，直接测试加密时间性能
"""

import numpy as np
import time
import json
from performance_comparison import PerformanceComparator, run_performance_comparison


def quick_performance_test():
    """
    快速性能测试 - 使用少量图像快速对比
    """
    print("\n" + "=" * 70)
    print("快速性能测试：默认参数 vs 优化参数")
    print("=" * 70)
    
    # 创建3个不同尺寸的测试图像
    test_sizes = [128, 256, 512]
    test_images = [np.random.randint(0, 256, (s, s), dtype=np.uint8) for s in test_sizes]
    
    print(f"\n测试图像尺寸: {test_sizes}")
    
    # 尝试加载优化参数
    ga_tau = None
    aco_tau = None
    default_tau = [10.0, 76.0, 3.0, 0.2, 0.1, 0.1, 0.2]
    
    try:
        with open('results/data/ga_optimization.json', 'r') as f:
            ga_data = json.load(f)
            ga_tau = np.array(ga_data['best_tau'])
            print(f"✓ 已加载GA优化参数")
    except:
        print("✗ 未找到GA优化结果，将使用默认参数对比")
    
    try:
        with open('results/data/aco_optimization.json', 'r') as f:
            aco_data = json.load(f)
            aco_tau = np.array(aco_data['best_tau'])
            print(f"✓ 已加载ACO优化参数")
    except:
        print("✗ 未找到ACO优化结果，将使用默认参数对比")
    
    # 运行对比
    comparator = PerformanceComparator()
    results = comparator.compare_all_methods(
        test_images, 
        ga_tau=ga_tau, 
        aco_tau=aco_tau,
        default_tau=default_tau
    )
    
    # 打印结果
    comparator.print_comparison_report()
    
    # 保存结果
    comparator.save_results('results/data/quick_performance_test.json')
    
    print("\n" + "=" * 70)
    print("快速测试完成！")
    print("=" * 70)


if __name__ == "__main__":
    quick_performance_test()
