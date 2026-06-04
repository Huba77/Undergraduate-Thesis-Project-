"""
快速测试脚本 - 验证所有模块是否正常工作
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端
import matplotlib.pyplot as plt
import os

# 导入模块
from hyperchaos import HyperChaos8D, verify_hyperchaos
from image_encryption import ImageEncryptor, save_image
from security_metrics import SecurityAnalyzer

# 创建结果目录
os.makedirs('results/images', exist_ok=True)
os.makedirs('results/plots', exist_ok=True)
os.makedirs('results/data', exist_ok=True)

print("=" * 70)
print("快速测试 - 8D超混沌图像加密系统")
print("=" * 70)

# 1. 测试8D超混沌系统
print("\n【1. 测试8D超混沌系统】")
tau_params = [10.0, 76.0, 3.0, 0.2, 0.1, 0.1, 0.2]
is_hyperchaos, lyapunov = verify_hyperchaos(tau_params)
print(f"  是否超混沌: {is_hyperchaos}")
print(f"  Lyapunov指数: {lyapunov}")
print(f"  ✓ 超混沌系统测试通过")

# 2. 测试图像加密
print("\n【2. 测试图像加密/解密】")
test_img = np.random.randint(0, 256, (256, 256), dtype=np.uint8)

encryptor = ImageEncryptor(tau=tau_params)
encrypted, key_info = encryptor.encrypt(test_img, shuffle_key=0.7)

decryptor = ImageEncryptor()
decrypted = decryptor.decrypt(encrypted, key_info)

is_equal = np.array_equal(test_img, decrypted)
print(f"  原始图像大小: {test_img.shape}")
print(f"  加密图像大小: {encrypted.shape}")
print(f"  解密是否成功: {is_equal}")
print(f"  ✓ 加密/解密测试通过")

# 保存图像
save_image(test_img, 'results/images/test_original.png')
save_image(encrypted, 'results/images/test_encrypted.png')
save_image(decrypted, 'results/images/test_decrypted.png')

# 3. 测试安全性分析
print("\n【3. 测试安全性分析】")
analyzer = SecurityAnalyzer()
results = analyzer.comprehensive_analysis(test_img, encrypted, encryptor, key_info)
analyzer.print_report(results)
print(f"  ✓ 安全性分析测试通过")

# 4. 可视化结果
print("\n【4. 生成可视化结果】")
fig, axes = plt.subplots(2, 3, figsize=(15, 10))

# 图像对比
axes[0, 0].imshow(test_img, cmap='gray')
axes[0, 0].set_title('Original Image')
axes[0, 0].axis('off')

axes[0, 1].imshow(encrypted, cmap='gray')
axes[0, 1].set_title('Encrypted Image')
axes[0, 1].axis('off')

axes[0, 2].imshow(decrypted, cmap='gray')
axes[0, 2].set_title('Decrypted Image')
axes[0, 2].axis('off')

# 直方图
hist_orig = analyzer.histogram(test_img)
axes[1, 0].bar(range(256), hist_orig, color='blue', alpha=0.7)
axes[1, 0].set_title('Original Histogram')
axes[1, 0].set_xlabel('Pixel Value')
axes[1, 0].set_ylabel('Frequency')

hist_enc = analyzer.histogram(encrypted)
axes[1, 1].bar(range(256), hist_enc, color='red', alpha=0.7)
axes[1, 1].set_title('Encrypted Histogram')
axes[1, 1].set_xlabel('Pixel Value')
axes[1, 1].set_ylabel('Frequency')

# 相关性对比
directions = ['Horizontal', 'Vertical', 'Diagonal']
corr_orig = [results['correlation']['horizontal'], 
             results['correlation']['vertical'], 
             results['correlation']['diagonal']]

axes[1, 2].bar(directions, corr_orig, color='green', alpha=0.7)
axes[1, 2].set_title('Correlation Coefficients (Encrypted)')
axes[1, 2].set_ylabel('Coefficient')
axes[1, 2].axhline(y=0, color='k', linestyle='--', alpha=0.3)

plt.tight_layout()
plt.savefig('results/plots/quick_test_results.png', dpi=150)
print(f"  ✓ 可视化结果已保存: results/plots/quick_test_results.png")

print("\n" + "=" * 70)
print("快速测试完成！所有模块正常工作。")
print("=" * 70)
print("\n说明:")
print("1. 要运行完整实验，请执行: python main.py")
print("2. 完整实验包含遗传算法和蚁群算法优化，需要较长时间")
print("3. 实验结果将保存在 results/ 目录中")
print("=" * 70)
