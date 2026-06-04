"""
性能对比分析模块 - 对比优化算法前后的加密性能
"""

import numpy as np
import time
import json
import matplotlib.pyplot as plt
from typing import Dict, List, Tuple
import os


class PerformanceComparator:
    """性能比较器：对比默认参数 vs 优化参数的性能"""
    
    def __init__(self):
        self.results = {
            'default': {},
            'ga_optimized': {},
            'aco_optimized': {}
        }
    
    def measure_encryption_time(self, encryptor, image: np.ndarray, 
                                iterations: int = 10) -> Dict:
        """
        测量加密/解密时间（多次取平均）
        
        Args:
            encryptor: 加密器实例
            image: 测试图像
            iterations: 重复次数
            
        Returns:
            包含平均时间和标准差的字典
        """
        encrypt_times = []
        decrypt_times = []
        
        # 预热
        _, key_info = encryptor.encrypt(image)
        encryptor.decrypt(_, key_info)
        
        for _ in range(iterations):
            # 测量加密时间
            start = time.perf_counter()
            encrypted, key_info = encryptor.encrypt(image)
            encrypt_time = time.perf_counter() - start
            encrypt_times.append(encrypt_time)
            
            # 测量解密时间
            start = time.perf_counter()
            decrypted = encryptor.decrypt(encrypted, key_info)
            decrypt_time = time.perf_counter() - start
            decrypt_times.append(decrypt_time)
        
        return {
            'encrypt_mean': np.mean(encrypt_times),
            'encrypt_std': np.std(encrypt_times),
            'decrypt_mean': np.mean(decrypt_times),
            'decrypt_std': np.std(decrypt_times),
            'total_mean': np.mean(encrypt_times) + np.mean(decrypt_times),
            'iterations': iterations
        }
    
    def compare_all_methods(self, test_images: List[np.ndarray], 
                           ga_tau: np.ndarray = None,
                           aco_tau: np.ndarray = None,
                           default_tau: List[float] = None) -> Dict:
        """
        对比三种方法的性能：默认参数、GA优化、ACO优化
        
        Args:
            test_images: 测试图像列表
            ga_tau: GA优化后的参数
            aco_tau: ACO优化后的参数
            default_tau: 默认参数
            
        Returns:
            完整的对比结果
        """
        from image_encryption import ImageEncryptor
        
        print("\n" + "=" * 70)
        print("性能对比分析：默认参数 vs 优化算法参数")
        print("=" * 70)
        
        # 默认参数
        if default_tau is None:
            default_tau = [10.0, 76.0, 3.0, 0.2, 0.1, 0.1, 0.2]
        
        results_summary = {
            'default': {'encrypt': [], 'decrypt': [], 'total': []},
            'ga_optimized': {'encrypt': [], 'decrypt': [], 'total': []},
            'aco_optimized': {'encrypt': [], 'decrypt': [], 'total': []}
        }
        
        for idx, img in enumerate(test_images):
            print(f"\n测试图像 {idx+1}/{len(test_images)}: {img.shape}")
            
            # 1. 默认参数测试
            print("  测试默认参数...")
            encryptor_default = ImageEncryptor(tau=default_tau)
            perf_default = self.measure_encryption_time(encryptor_default, img)
            results_summary['default']['encrypt'].append(perf_default['encrypt_mean'])
            results_summary['default']['decrypt'].append(perf_default['decrypt_mean'])
            results_summary['default']['total'].append(perf_default['total_mean'])
            
            # 2. GA优化参数测试
            if ga_tau is not None:
                print("  测试GA优化参数...")
                encryptor_ga = ImageEncryptor(tau=ga_tau)
                perf_ga = self.measure_encryption_time(encryptor_ga, img)
                results_summary['ga_optimized']['encrypt'].append(perf_ga['encrypt_mean'])
                results_summary['ga_optimized']['decrypt'].append(perf_ga['decrypt_mean'])
                results_summary['ga_optimized']['total'].append(perf_ga['total_mean'])
            
            # 3. ACO优化参数测试
            if aco_tau is not None:
                print("  测试ACO优化参数...")
                encryptor_aco = ImageEncryptor(tau=aco_tau)
                perf_aco = self.measure_encryption_time(encryptor_aco, img)
                results_summary['aco_optimized']['encrypt'].append(perf_aco['encrypt_mean'])
                results_summary['aco_optimized']['decrypt'].append(perf_aco['decrypt_mean'])
                results_summary['aco_optimized']['total'].append(perf_aco['total_mean'])
        
        # 计算统计数据
        self.results = self._compute_statistics(results_summary)
        
        return self.results
    
    def _compute_statistics(self, raw_results: Dict) -> Dict:
        """计算统计结果"""
        stats = {}
        for method, data in raw_results.items():
            if data['encrypt']:  # 如果有数据
                stats[method] = {
                    'encrypt_mean': np.mean(data['encrypt']),
                    'encrypt_std': np.std(data['encrypt']),
                    'decrypt_mean': np.mean(data['decrypt']),
                    'decrypt_std': np.std(data['decrypt']),
                    'total_mean': np.mean(data['total']),
                    'total_std': np.std(data['total']),
                    'raw_data': data
                }
        return stats
    
    def print_comparison_report(self):
        """打印对比报告"""
        print("\n" + "=" * 70)
        print("性能对比报告")
        print("=" * 70)
        
        # 提取数据
        methods = list(self.results.keys())
        
        # 创建对比表格
        print(f"\n{'方法':<20} {'加密时间(s)':<15} {'解密时间(s)':<15} {'总时间(s)':<15}")
        print("-" * 70)
        
        for method in methods:
            r = self.results[method]
            name_map = {
                'default': '默认参数',
                'ga_optimized': 'GA优化参数',
                'aco_optimized': 'ACO优化参数'
            }
            print(f"{name_map.get(method, method):<20} "
                  f"{r['encrypt_mean']:.4f}±{r['encrypt_std']:.4f}   "
                  f"{r['decrypt_mean']:.4f}±{r['decrypt_std']:.4f}   "
                  f"{r['total_mean']:.4f}±{r['total_std']:.4f}")
        
        # 计算提升百分比
        if 'default' in self.results and len(methods) > 1:
            print("\n" + "=" * 70)
            print("性能提升分析（相对于默认参数）")
            print("=" * 70)
            
            default_total = self.results['default']['total_mean']
            
            for method in methods:
                if method != 'default':
                    optimized_total = self.results[method]['total_mean']
                    improvement = ((default_total - optimized_total) / default_total) * 100
                    speed_ratio = default_total / optimized_total
                    
                    name_map = {
                        'ga_optimized': 'GA优化',
                        'aco_optimized': 'ACO优化'
                    }
                    
                    print(f"\n{name_map.get(method, method)}:")
                    print(f"  时间减少: {improvement:.2f}%")
                    print(f"  加速比: {speed_ratio:.2f}x")
                    print(f"  默认参数: {default_total:.4f}s → 优化后: {optimized_total:.4f}s")
    
    def plot_comparison(self, save_path: str = 'results/plots/performance_comparison.png'):
        """绘制性能对比图"""
        fig, axes = plt.subplots(1, 3, figsize=(18, 6))
        
        methods = list(self.results.keys())
        method_names = ['Default', 'GA Optimized', 'ACO Optimized']
        colors = ['#3498db', '#e74c3c', '#2ecc71']
        
        # 数据准备
        encrypt_means = [self.results[m]['encrypt_mean'] for m in methods]
        encrypt_stds = [self.results[m]['encrypt_std'] for m in methods]
        decrypt_means = [self.results[m]['decrypt_mean'] for m in methods]
        decrypt_stds = [self.results[m]['decrypt_std'] for m in methods]
        total_means = [self.results[m]['total_mean'] for m in methods]
        total_stds = [self.results[m]['total_std'] for m in methods]
        
        x = np.arange(len(methods))
        width = 0.6
        
        # 加密时间对比
        bars1 = axes[0].bar(x, encrypt_means, width, yerr=encrypt_stds, 
                           color=colors[:len(methods)], alpha=0.8, capsize=5)
        axes[0].set_ylabel('Time (seconds)', fontsize=12)
        axes[0].set_title('Encryption Time Comparison', fontsize=14, fontweight='bold')
        axes[0].set_xticks(x)
        axes[0].set_xticklabels(method_names[:len(methods)], fontsize=10)
        axes[0].grid(axis='y', alpha=0.3)
        
        # 添加数值标签
        for bar, val in zip(bars1, encrypt_means):
            axes[0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.001,
                        f'{val:.4f}s', ha='center', va='bottom', fontsize=9)
        
        # 解密时间对比
        bars2 = axes[1].bar(x, decrypt_means, width, yerr=decrypt_stds,
                           color=colors[:len(methods)], alpha=0.8, capsize=5)
        axes[1].set_ylabel('Time (seconds)', fontsize=12)
        axes[1].set_title('Decryption Time Comparison', fontsize=14, fontweight='bold')
        axes[1].set_xticks(x)
        axes[1].set_xticklabels(method_names[:len(methods)], fontsize=10)
        axes[1].grid(axis='y', alpha=0.3)
        
        for bar, val in zip(bars2, decrypt_means):
            axes[1].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.001,
                        f'{val:.4f}s', ha='center', va='bottom', fontsize=9)
        
        # 总时间对比
        bars3 = axes[2].bar(x, total_means, width, yerr=total_stds,
                           color=colors[:len(methods)], alpha=0.8, capsize=5)
        axes[2].set_ylabel('Time (seconds)', fontsize=12)
        axes[2].set_title('Total Time Comparison', fontsize=14, fontweight='bold')
        axes[2].set_xticks(x)
        axes[2].set_xticklabels(method_names[:len(methods)], fontsize=10)
        axes[2].grid(axis='y', alpha=0.3)
        
        for bar, val in zip(bars3, total_means):
            axes[2].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.001,
                        f'{val:.4f}s', ha='center', va='bottom', fontsize=9)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"\n性能对比图已保存: {save_path}")
        plt.close()
        
        # 绘制加速比图
        if len(methods) > 1 and 'default' in self.results:
            fig, ax = plt.subplots(figsize=(10, 6))
            
            default_total = self.results['default']['total_mean']
            speedups = []
            labels = []
            
            for method in methods:
                if method != 'default':
                    speedup = default_total / self.results[method]['total_mean']
                    speedups.append(speedup)
                    labels.append(method.replace('_', '\n').title())
            
            bars = ax.bar(labels, speedups, color=['#e74c3c', '#2ecc71'], alpha=0.8)
            ax.axhline(y=1, color='black', linestyle='--', linewidth=2, label='Baseline (Default)')
            ax.set_ylabel('Speedup Ratio', fontsize=12)
            ax.set_title('Performance Speedup: Optimized vs Default', fontsize=14, fontweight='bold')
            ax.grid(axis='y', alpha=0.3)
            ax.legend()
            
            # 添加数值标签
            for bar, val in zip(bars, speedups):
                ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02,
                       f'{val:.2f}x', ha='center', va='bottom', fontsize=12, fontweight='bold')
            
            speedup_path = save_path.replace('.png', '_speedup.png')
            plt.tight_layout()
            plt.savefig(speedup_path, dpi=150, bbox_inches='tight')
            print(f"加速比图已保存: {speedup_path}")
            plt.close()
    
    def save_results(self, filepath: str = 'results/data/performance_comparison.json'):
        """保存结果到JSON"""
        # 转换为可序列化的格式
        serializable_results = {}
        for method, data in self.results.items():
            serializable_results[method] = {
                k: float(v) if isinstance(v, (np.floating, np.integer)) else 
                   v.tolist() if isinstance(v, np.ndarray) else v
                for k, v in data.items() if k != 'raw_data'
            }
        
        with open(filepath, 'w') as f:
            json.dump(serializable_results, f, indent=2)
        
        print(f"性能对比结果已保存: {filepath}")


def run_performance_comparison(test_images=None, image_size=256):
    """
    运行完整的性能对比实验
    
    Args:
        test_images: 测试图像列表，如果为None则自动生成
        image_size: 自动生成图像的尺寸
    """
    from genetic_algorithm import create_test_images
    from hyperchaos import verify_hyperchaos
    
    print("\n" + "=" * 70)
    print("实验: 优化算法前后性能对比")
    print("=" * 70)
    
    # 创建测试图像
    if test_images is None:
        print(f"\n创建测试图像 (尺寸: {image_size}x{image_size})...")
        test_images = create_test_images(count=5, size=image_size)
    
    print(f"使用 {len(test_images)} 个测试图像进行性能测试")
    
    # 加载优化结果
    ga_tau = None
    aco_tau = None
    
    try:
        with open('results/data/ga_optimization.json', 'r') as f:
            ga_data = json.load(f)
            ga_tau = np.array(ga_data['best_tau'])
            print(f"\n已加载GA优化参数: {ga_tau}")
            is_hc, le = verify_hyperchaos(ga_tau)
            print(f"GA参数超混沌验证: {is_hc}, 正Lyapunov指数: {np.sum(le > 0.01)}")
    except FileNotFoundError:
        print("\n警告: 未找到GA优化结果，将跳过GA对比")
    
    try:
        with open('results/data/aco_optimization.json', 'r') as f:
            aco_data = json.load(f)
            aco_tau = np.array(aco_data['best_tau'])
            print(f"\n已加载ACO优化参数: {aco_tau}")
            is_hc, le = verify_hyperchaos(aco_tau)
            print(f"ACO参数超混沌验证: {is_hc}, 正Lyapunov指数: {np.sum(le > 0.01)}")
    except FileNotFoundError:
        print("\n警告: 未找到ACO优化结果，将跳过ACO对比")
    
    # 运行对比
    comparator = PerformanceComparator()
    results = comparator.compare_all_methods(test_images, ga_tau, aco_tau)
    
    # 打印报告
    comparator.print_comparison_report()
    
    # 绘制图表
    comparator.plot_comparison()
    
    # 保存结果
    comparator.save_results()
    
    return results


if __name__ == "__main__":
    run_performance_comparison()
