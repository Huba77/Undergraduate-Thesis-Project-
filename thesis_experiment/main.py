"""
主程序 - 8D超混沌图像加密实验

本程序包含:
1. 8D超混沌系统实现
2. 图像加密/解密
3. 遗传算法优化
4. 蚁群算法优化
5. 安全性评估
6. 性能对比分析（新增）
"""

import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
import os
import time
import json

# 导入自定义模块
from hyperchaos import HyperChaos8D, verify_hyperchaos
from image_encryption import ImageEncryptor, load_image, save_image
from genetic_algorithm import GeneticAlgorithm, create_test_images
from ant_colony import AntColonyOptimizer, ContinuousACO
from security_metrics import SecurityAnalyzer
from performance_comparison import PerformanceComparator, run_performance_comparison


def setup_directories():
    """创建必要的目录"""
    dirs = ['results', 'results/images', 'results/plots', 'results/data']
    for d in dirs:
        os.makedirs(d, exist_ok=True)


def experiment_1_basic_encryption(test_image_path=None):
    """
    实验1: 基本加密/解密测试
    """
    print("\n" + "=" * 70)
    print("实验1: 基本图像加密/解密测试")
    print("=" * 70)
    
    # 创建或加载测试图像
    if test_image_path and os.path.exists(test_image_path):
        print(f"\n加载测试图像: {test_image_path}")
        plain_img = load_image(test_image_path)
    else:
        print("\n创建测试图像...")
        plain_img = np.random.randint(0, 256, (256, 256), dtype=np.uint8)
    
    print(f"图像大小: {plain_img.shape}")
    
    # 初始化加密器
    print("\n初始化加密器...")
    tau_params = [10.0, 76.0, 3.0, 0.2, 0.1, 0.1, 0.2]
    initial_state = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0]
    encryptor = ImageEncryptor(tau=tau_params, initial_state=initial_state)
    
    # 加密
    print("加密图像...")
    start_time = time.time()
    encrypted, key_info = encryptor.encrypt(plain_img, shuffle_key=0.7)
    encrypt_time = time.time() - start_time
    print(f"加密时间: {encrypt_time:.4f} 秒")
    
    # 保存加密图像
    save_image(encrypted, 'results/images/encrypted.png')
    print("加密图像已保存: results/images/encrypted.png")
    
    # 解密
    print("\n解密图像...")
    decryptor = ImageEncryptor()
    start_time = time.time()
    decrypted = decryptor.decrypt(encrypted, key_info)
    decrypt_time = time.time() - start_time
    print(f"解密时间: {decrypt_time:.4f} 秒")
    
    # 保存解密图像
    save_image(decrypted, 'results/images/decrypted.png')
    print("解密图像已保存: results/images/decrypted.png")
    
    # 验证
    print("\n验证结果...")
    if len(plain_img.shape) == 3:
        from image_encryption import cv2
        plain_gray = cv2.cvtColor(plain_img, cv2.COLOR_RGB2GRAY)
    else:
        plain_gray = plain_img
    
    is_equal = np.array_equal(plain_gray, decrypted)
    print(f"解密成功: {is_equal}")
    
    if not is_equal:
        diff = np.sum(plain_gray != decrypted)
        print(f"不同像素数: {diff}")
        mse = np.mean((plain_gray.astype(float) - decrypted.astype(float)) ** 2)
        print(f"MSE: {mse:.2f}")
    
    # 可视化
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    
    if len(plain_img.shape) == 3:
        axes[0].imshow(plain_img)
    else:
        axes[0].imshow(plain_img, cmap='gray')
    axes[0].set_title('Original Image')
    axes[0].axis('off')
    
    axes[1].imshow(encrypted, cmap='gray')
    axes[1].set_title('Encrypted Image')
    axes[1].axis('off')
    
    axes[2].imshow(decrypted, cmap='gray')
    axes[2].set_title('Decrypted Image')
    axes[2].axis('off')
    
    plt.tight_layout()
    plt.savefig('results/plots/experiment1_encryption.png', dpi=150)
    print("\n可视化结果已保存: results/plots/experiment1_encryption.png")
    plt.close()
    
    return is_equal


def experiment_2_security_analysis(test_image_path=None):
    """
    实验2: 安全性分析
    """
    print("\n" + "=" * 70)
    print("实验2: 安全性分析")
    print("=" * 70)
    
    # 创建或加载测试图像
    if test_image_path and os.path.exists(test_image_path):
        print(f"\n加载测试图像: {test_image_path}")
        plain_img = load_image(test_image_path)
    else:
        print("\n创建测试图像...")
        plain_img = np.random.randint(0, 256, (256, 256), dtype=np.uint8)
    
    # 加密
    print("\n加密图像...")
    tau_params = [10.0, 76.0, 3.0, 0.2, 0.1, 0.1, 0.2]
    initial_state = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0]
    encryptor = ImageEncryptor(tau=tau_params, initial_state=initial_state)
    encrypted, key_info = encryptor.encrypt(plain_img, shuffle_key=0.7)
    
    # 安全性分析
    print("\n进行安全性分析...")
    analyzer = SecurityAnalyzer()
    
    if len(plain_img.shape) == 3:
        from image_encryption import cv2
        plain_gray = cv2.cvtColor(plain_img, cv2.COLOR_RGB2GRAY)
    else:
        plain_gray = plain_img
    
    results = analyzer.comprehensive_analysis(
        plain_gray, encrypted, encryptor, key_info
    )
    
    # 打印报告
    analyzer.print_report(results)
    
    # 保存结果
    with open('results/data/security_analysis.json', 'w') as f:
        # 转换numpy类型为Python类型
        results_serializable = {}
        for k, v in results.items():
            if isinstance(v, np.ndarray):
                results_serializable[k] = v.tolist()
            elif isinstance(v, np.floating):
                results_serializable[k] = float(v)
            elif isinstance(v, dict):
                results_serializable[k] = {kk: float(vv) if isinstance(vv, np.floating) else vv 
                                           for kk, vv in v.items()}
            else:
                results_serializable[k] = v
        json.dump(results_serializable, f, indent=2)
    
    print("\n分析结果已保存: results/data/security_analysis.json")
    
    # 可视化直方图
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    
    # 原始图像直方图
    hist_plain = analyzer.histogram(plain_gray)
    axes[0, 0].bar(range(256), hist_plain, color='blue', alpha=0.7)
    axes[0, 0].set_title('Original Image Histogram')
    axes[0, 0].set_xlabel('Pixel Value')
    axes[0, 0].set_ylabel('Frequency')
    
    # 加密图像直方图
    hist_encrypted = analyzer.histogram(encrypted)
    axes[0, 1].bar(range(256), hist_encrypted, color='red', alpha=0.7)
    axes[0, 1].set_title('Encrypted Image Histogram')
    axes[0, 1].set_xlabel('Pixel Value')
    axes[0, 1].set_ylabel('Frequency')
    
    # 原始图像
    axes[1, 0].imshow(plain_gray, cmap='gray')
    axes[1, 0].set_title('Original Image')
    axes[1, 0].axis('off')
    
    # 加密图像
    axes[1, 1].imshow(encrypted, cmap='gray')
    axes[1, 1].set_title('Encrypted Image')
    axes[1, 1].axis('off')
    
    plt.tight_layout()
    plt.savefig('results/plots/experiment2_histogram.png', dpi=150)
    print("直方图已保存: results/plots/experiment2_histogram.png")
    plt.close()
    
    return results


def experiment_3_genetic_algorithm():
    """
    实验3: 遗传算法优化
    """
    print("\n" + "=" * 70)
    print("实验3: 遗传算法优化8D超混沌参数")
    print("=" * 70)
    
    # 创建测试图像
    print("\n创建测试图像...")
    test_images = create_test_images(count=3, size=128)
    print(f"创建了 {len(test_images)} 个测试图像")
    
    # 初始化遗传算法
    print("\n初始化遗传算法...")
    ga = GeneticAlgorithm(
        population_size=30,
        generations=50,
        crossover_rate=0.8,
        mutation_rate=0.1,
        elitism=0.1
    )
    
    # 运行优化
    print("\n运行遗传算法优化...")
    print("(这可能需要一些时间...)")
    start_time = time.time()
    best_tau, best_fitness = ga.optimize(test_images, verbose=True)
    ga_time = time.time() - start_time
    
    print(f"\n优化完成! 耗时: {ga_time:.2f} 秒")
    print(f"最优参数 (tau): {best_tau}")
    print(f"最优适应度: {best_fitness:.4f}")
    
    # 验证超混沌状态
    is_hyperchaos, lyapunov = verify_hyperchaos(best_tau)
    print(f"\n是否超混沌: {is_hyperchaos}")
    print(f"Lyapunov指数: {lyapunov}")
    print(f"正指数个数: {np.sum(lyapunov > 0.01)}")
    
    # 保存结果
    ga_result = {
        'best_tau': best_tau.tolist(),
        'best_fitness': float(best_fitness),
        'is_hyperchaos': bool(is_hyperchaos),
        'lyapunov': lyapunov.tolist(),
        'time': ga_time,
        'history': ga.get_optimization_history()
    }
    
    with open('results/data/ga_optimization.json', 'w') as f:
        json.dump(ga_result, f, indent=2)
    
    print("\n优化结果已保存: results/data/ga_optimization.json")
    
    # 绘制优化过程
    history = ga.get_optimization_history()
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(history['best_fitness'], label='Best Fitness', linewidth=2)
    ax.plot(history['avg_fitness'], label='Average Fitness', linewidth=2, alpha=0.7)
    ax.set_xlabel('Generation')
    ax.set_ylabel('Fitness')
    ax.set_title('Genetic Algorithm Optimization Process')
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('results/plots/experiment3_ga_optimization.png', dpi=150)
    print("优化过程图已保存: results/plots/experiment3_ga_optimization.png")
    plt.close()
    
    return best_tau, best_fitness


def experiment_4_ant_colony():
    """
    实验4: 蚁群算法优化
    """
    print("\n" + "=" * 70)
    print("实验4: 蚁群算法优化8D超混沌参数")
    print("=" * 70)
    
    # 创建测试图像
    print("\n创建测试图像...")
    test_images = create_test_images(count=3, size=128)
    print(f"创建了 {len(test_images)} 个测试图像")
    
    # 初始化连续蚁群算法
    print("\n初始化连续蚁群算法...")
    caco = ContinuousACO(
        n_ants=20,
        n_iterations=50,
        evaporation_rate=0.05
    )
    
    # 运行优化
    print("\n运行蚁群算法优化...")
    print("(这可能需要一些时间...)")
    start_time = time.time()
    best_tau, best_fitness = caco.optimize(test_images, verbose=True)
    aco_time = time.time() - start_time
    
    print(f"\n优化完成! 耗时: {aco_time:.2f} 秒")
    print(f"最优参数 (tau): {best_tau}")
    print(f"最优适应度: {best_fitness:.4f}")
    
    # 验证超混沌状态
    is_hyperchaos, lyapunov = verify_hyperchaos(best_tau)
    print(f"\n是否超混沌: {is_hyperchaos}")
    print(f"Lyapunov指数: {lyapunov}")
    print(f"正指数个数: {np.sum(lyapunov > 0.01)}")
    
    # 保存结果
    aco_result = {
        'best_tau': best_tau.tolist(),
        'best_fitness': float(best_fitness),
        'is_hyperchaos': bool(is_hyperchaos),
        'lyapunov': lyapunov.tolist(),
        'time': aco_time,
        'history': caco.get_optimization_history()
    }
    
    with open('results/data/aco_optimization.json', 'w') as f:
        json.dump(aco_result, f, indent=2)
    
    print("\n优化结果已保存: results/data/aco_optimization.json")
    
    # 绘制优化过程
    history = caco.get_optimization_history()
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(history['best_fitness'], label='Best Fitness', linewidth=2)
    ax.plot(history['avg_fitness'], label='Average Fitness', linewidth=2, alpha=0.7)
    ax.set_xlabel('Iteration')
    ax.set_ylabel('Fitness')
    ax.set_title('Ant Colony Optimization Process')
    ax.legend()
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig('results/plots/experiment4_aco_optimization.png', dpi=150)
    print("优化过程图已保存: results/plots/experiment4_aco_optimization.png")
    plt.close()
    
    return best_tau, best_fitness


def experiment_5_compare_algorithms():
    """
    实验5: 比较遗传算法和蚁群算法
    """
    print("\n" + "=" * 70)
    print("实验5: 算法比较")
    print("=" * 70)
    
    # 加载优化结果
    try:
        with open('results/data/ga_optimization.json', 'r') as f:
            ga_result = json.load(f)
        with open('results/data/aco_optimization.json', 'r') as f:
            aco_result = json.load(f)
    except FileNotFoundError:
        print("请先运行实验3和实验4!")
        return
    
    # 比较结果
    print("\n【算法比较结果】")
    print("-" * 50)
    print(f"{'指标':<25} {'遗传算法':<15} {'蚁群算法':<15}")
    print("-" * 50)
    print(f"{'最优适应度':<25} {ga_result['best_fitness']:<15.4f} {aco_result['best_fitness']:<15.4f}")
    print(f"{'运行时间(秒)':<25} {ga_result['time']:<15.2f} {aco_result['time']:<15.2f}")
    print(f"{'是否超混沌':<25} {str(ga_result['is_hyperchaos']):<15} {str(aco_result['is_hyperchaos']):<15}")
    
    # 绘制比较图
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    
    # GA优化过程
    ga_history = ga_result['history']
    axes[0].plot(ga_history['best_fitness'], label='Best Fitness', linewidth=2)
    axes[0].plot(ga_history['avg_fitness'], label='Avg Fitness', linewidth=2, alpha=0.7)
    axes[0].set_xlabel('Generation')
    axes[0].set_ylabel('Fitness')
    axes[0].set_title('Genetic Algorithm')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    
    # ACO优化过程
    aco_history = aco_result['history']
    axes[1].plot(aco_history['best_fitness'], label='Best Fitness', linewidth=2, color='orange')
    axes[1].plot(aco_history['avg_fitness'], label='Avg Fitness', linewidth=2, alpha=0.7, color='green')
    axes[1].set_xlabel('Iteration')
    axes[1].set_ylabel('Fitness')
    axes[1].set_title('Ant Colony Optimization')
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('results/plots/experiment5_comparison.png', dpi=150)
    print("\n比较图已保存: results/plots/experiment5_comparison.png")
    plt.close()
    
    # 使用优化后的参数进行加密测试
    print("\n使用优化后的参数进行加密测试...")
    
    test_img = np.random.randint(0, 256, (256, 256), dtype=np.uint8)
    
    # GA优化参数
    ga_tau = np.array(ga_result['best_tau'])
    encryptor_ga = ImageEncryptor(tau=ga_tau)
    encrypted_ga, _ = encryptor_ga.encrypt(test_img)
    
    # ACO优化参数
    aco_tau = np.array(aco_result['best_tau'])
    encryptor_aco = ImageEncryptor(tau=aco_tau)
    encrypted_aco, _ = encryptor_aco.encrypt(test_img)
    
    # 安全性分析
    analyzer = SecurityAnalyzer()
    
    print("\n【GA优化参数加密结果】")
    entropy_ga = analyzer.information_entropy(encrypted_ga)
    npcr_ga, uaci_ga = analyzer.calculate_npcr_uaci(test_img, encrypted_ga)
    print(f"  信息熵: {entropy_ga:.4f}")
    print(f"  NPCR: {npcr_ga:.4f}")
    print(f"  UACI: {uaci_ga:.4f}")
    
    print("\n【ACO优化参数加密结果】")
    entropy_aco = analyzer.information_entropy(encrypted_aco)
    npcr_aco, uaci_aco = analyzer.calculate_npcr_uaci(test_img, encrypted_aco)
    print(f"  信息熵: {entropy_aco:.4f}")
    print(f"  NPCR: {npcr_aco:.4f}")
    print(f"  UACI: {uaci_aco:.4f}")


def experiment_6_performance_comparison():
    """
    实验6: 优化算法前后性能对比（新增）
    """
    print("\n" + "=" * 70)
    print("实验6: 优化算法前后加密性能对比")
    print("=" * 70)
    
    # 运行性能对比
    results = run_performance_comparison(image_size=512)
    
    return results


def run_all_experiments(test_image_path=None):
    """
    运行所有实验
    """
    print("\n" + "=" * 70)
    print("8D超混沌图像加密实验 - 完整实验流程")
    print("=" * 70)
    
    # 设置目录
    setup_directories()
    
    # 实验1: 基本加密/解密
    experiment_1_basic_encryption(test_image_path)
    
    # 实验2: 安全性分析
    experiment_2_security_analysis(test_image_path)
    
    # 实验3: 遗传算法优化
    experiment_3_genetic_algorithm()
    
    # 实验4: 蚁群算法优化
    experiment_4_ant_colony()
    
    # 实验5: 算法比较
    experiment_5_compare_algorithms()
    
    # 实验6: 性能对比（新增）
    experiment_6_performance_comparison()
    
    print("\n" + "=" * 70)
    print("所有实验完成!")
    print("结果保存在 'results/' 目录中")
    print("=" * 70)


if __name__ == "__main__":
    import sys
    
    # 检查是否有命令行参数
    if len(sys.argv) > 1:
        test_image = sys.argv[1]
    else:
        test_image = None
    
    # 运行所有实验
    run_all_experiments(test_image)
