"""
安全性评估指标模块
用于评估图像加密算法的安全性
"""

import numpy as np
from scipy.stats import entropy as scipy_entropy
import cv2


class SecurityAnalyzer:
    """
    图像加密安全性分析器
    包含各种安全性评估指标
    """
    
    def __init__(self):
        pass
    
    # ==================== 1. 直方图分析 ====================
    
    def histogram(self, image):
        """
        计算图像直方图
        
        参数:
            image: 输入图像
            
        返回:
            直方图数组 (256个bin)
        """
        if len(image.shape) == 3:
            image = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        hist, _ = np.histogram(image.flatten(), bins=256, range=(0, 256))
        return hist
    
    def histogram_uniformity(self, image):
        """
        计算直方图的均匀性
        
        返回值越接近1，表示直方图越均匀
        """
        hist = self.histogram(image)
        # 卡方统计量
        expected = np.mean(hist)
        chi_square = np.sum((hist - expected) ** 2 / (expected + 1e-10))
        
        # 归一化到0-1 (1表示完全均匀)
        uniformity = 1 / (1 + chi_square / len(hist))
        return uniformity
    
    def chi_square_test(self, image):
        """
        卡方检验
        
        返回值越小，表示直方图越均匀
        """
        hist = self.histogram(image)
        expected = np.mean(hist)
        chi_square = np.sum((hist - expected) ** 2 / (expected + 1e-10))
        return chi_square
    
    # ==================== 2. 相关性分析 ====================
    
    def correlation_coefficient(self, image, direction='horizontal', n_samples=10000):
        """
        计算相邻像素的相关系数
        
        参数:
            image: 输入图像
            direction: 方向 ('horizontal', 'vertical', 'diagonal')
            n_samples: 采样点数
            
        返回:
            相关系数
        """
        if len(image.shape) == 3:
            image = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        height, width = image.shape
        
        # 随机采样
        if direction == 'horizontal':
            x = np.random.randint(0, height, n_samples)
            y = np.random.randint(0, width - 1, n_samples)
            pixels1 = image[x, y]
            pixels2 = image[x, y + 1]
        elif direction == 'vertical':
            x = np.random.randint(0, height - 1, n_samples)
            y = np.random.randint(0, width, n_samples)
            pixels1 = image[x, y]
            pixels2 = image[x + 1, y]
        elif direction == 'diagonal':
            x = np.random.randint(0, height - 1, n_samples)
            y = np.random.randint(0, width - 1, n_samples)
            pixels1 = image[x, y]
            pixels2 = image[x + 1, y + 1]
        else:
            raise ValueError("direction must be 'horizontal', 'vertical', or 'diagonal'")
        
        # 计算相关系数
        mean1, mean2 = np.mean(pixels1), np.mean(pixels2)
        std1, std2 = np.std(pixels1), np.std(pixels2)
        
        if std1 == 0 or std2 == 0:
            return 0.0
        
        correlation = np.mean((pixels1 - mean1) * (pixels2 - mean2)) / (std1 * std2)
        return correlation
    
    def correlation_analysis(self, image, n_samples=10000):
        """
        综合分析三个方向的相关系数
        
        返回:
            dict: 包含三个方向的相关系数
        """
        return {
            'horizontal': self.correlation_coefficient(image, 'horizontal', n_samples),
            'vertical': self.correlation_coefficient(image, 'vertical', n_samples),
            'diagonal': self.correlation_coefficient(image, 'diagonal', n_samples)
        }
    
    # ==================== 3. 信息熵 ====================
    
    def information_entropy(self, image):
        """
        计算图像的信息熵
        
        对于8位灰度图像，理想值为8
        """
        if len(image.shape) == 3:
            image = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        hist = self.histogram(image)
        probabilities = hist / np.sum(hist)
        
        # 移除零概率
        probabilities = probabilities[probabilities > 0]
        
        return -np.sum(probabilities * np.log2(probabilities))
    
    # ==================== 4. 差分攻击分析 ====================
    
    def calculate_npcr_uaci(self, image1, image2):
        """
        计算NPCR和UACI
        
        NPCR: 像素改变率 (Number of Pixels Change Rate)
        UACI: 统一平均变化强度 (Unified Average Changing Intensity)
        
        参数:
            image1, image2: 两幅图像 (通常是一幅图像改变一个像素后的加密结果)
            
        返回:
            NPCR, UACI
        """
        if len(image1.shape) == 3:
            image1 = cv2.cvtColor(image1, cv2.COLOR_RGB2GRAY)
        if len(image2.shape) == 3:
            image2 = cv2.cvtColor(image2, cv2.COLOR_RGB2GRAY)
        
        height, width = image1.shape
        
        # NPCR
        diff = (image1 != image2).astype(np.float32)
        npcr = np.sum(diff) / (height * width)
        
        # UACI
        uaci = np.sum(np.abs(image1.astype(np.float32) - image2.astype(np.float32))) / (255 * height * width)
        
        return npcr, uaci
    
    def differential_analysis(self, encryptor, plain_image, key_info, n_tests=10):
        """
        差分攻击分析
        
        通过改变一个像素，观察加密结果的变化
        
        参数:
            encryptor: 加密器实例
            plain_image: 原始图像
            key_info: 密钥信息
            n_tests: 测试次数
            
        返回:
            平均NPCR和UACI
        """
        npcr_list = []
        uaci_list = []
        
        height, width = plain_image.shape[:2]
        
        for _ in range(n_tests):
            # 随机选择一个像素
            x = np.random.randint(0, height)
            y = np.random.randint(0, width)
            
            # 原始图像加密
            encrypted1, _ = encryptor.encrypt(plain_image)
            
            # 改变一个像素
            modified_image = plain_image.astype(np.int16).copy()
            if len(modified_image.shape) == 3:
                modified_image[x, y, 0] = (modified_image[x, y, 0] + 1) % 256
            else:
                modified_image[x, y] = (modified_image[x, y] + 1) % 256
            modified_image = modified_image.astype(np.uint8)
            
            # 修改后的图像加密
            encrypted2, _ = encryptor.encrypt(modified_image)
            
            # 计算NPCR和UACI
            npcr, uaci = self.calculate_npcr_uaci(encrypted1, encrypted2)
            npcr_list.append(npcr)
            uaci_list.append(uaci)
        
        return np.mean(npcr_list), np.mean(uaci_list)
    
    # ==================== 5. 密钥敏感性分析 ====================
    
    def key_sensitivity_analysis(self, encryptor, plain_image, key_info, 
                                  delta=1e-10, n_tests=5):
        """
        密钥敏感性分析
        
        测试密钥微小变化对加密结果的影响
        
        参数:
            encryptor: 加密器实例
            plain_image: 原始图像
            key_info: 密钥信息
            delta: 密钥变化量
            n_tests: 测试次数
            
        返回:
            平均NPCR和UACI
        """
        npcr_list = []
        uaci_list = []
        
        # 使用原始密钥加密
        encrypted1, _ = encryptor.encrypt(plain_image)
        
        for _ in range(n_tests):
            # 修改密钥
            modified_key_info = key_info.copy()
            if 'initial_state' in key_info and key_info['initial_state'] is not None:
                modified_initial = key_info['initial_state'].copy()
                # 随机选择一个维度进行微小修改
                idx = np.random.randint(0, len(modified_initial))
                modified_initial[idx] += delta
                modified_key_info['initial_state'] = modified_initial
            
            # 使用修改后的密钥加密
            from image_encryption import ImageEncryptor
            modified_encryptor = ImageEncryptor(
                tau=modified_key_info.get('tau'),
                initial_state=modified_key_info.get('initial_state')
            )
            encrypted2, _ = modified_encryptor.encrypt(plain_image)
            
            # 计算NPCR和UACI
            npcr, uaci = self.calculate_npcr_uaci(encrypted1, encrypted2)
            npcr_list.append(npcr)
            uaci_list.append(uaci)
        
        return np.mean(npcr_list), np.mean(uaci_list)
    
    # ==================== 6. 密钥空间分析 ====================
    
    def key_space_analysis(self, key_precision=1e-14):
        """
        密钥空间分析
        
        参数:
            key_precision: 密钥精度
            
        返回:
            密钥空间大小 (以2为底的对数)
        """
        # 8D超混沌系统有7个参数 + 8个初始状态 = 15个密钥参数
        n_params = 15
        
        # 每个参数的精度
        precision_bits = int(-np.log2(key_precision))
        
        # 密钥空间
        key_space = n_params * precision_bits
        
        return key_space
    
    # ==================== 7. 综合评估 ====================
    
    def comprehensive_analysis(self, plain_image, encrypted_image, 
                                encryptor=None, key_info=None):
        """
        综合安全性分析
        
        参数:
            plain_image: 原始图像
            encrypted_image: 加密图像
            encryptor: 加密器实例 (可选，用于差分分析)
            key_info: 密钥信息 (可选，用于密钥敏感性分析)
            
        返回:
            包含各项指标的字典
        """
        results = {}
        
        # 1. 直方图分析
        print("  计算直方图...")
        results['histogram_uniformity'] = self.histogram_uniformity(encrypted_image)
        results['chi_square'] = self.chi_square_test(encrypted_image)
        
        # 2. 相关性分析
        print("  计算相关系数...")
        correlations = self.correlation_analysis(encrypted_image)
        results['correlation'] = correlations
        results['mean_correlation'] = np.mean(list(correlations.values()))
        
        # 3. 信息熵
        print("  计算信息熵...")
        results['entropy'] = self.information_entropy(encrypted_image)
        results['entropy_score'] = results['entropy'] / 8.0  # 归一化到0-1
        
        # 4. 差分攻击分析
        if encryptor is not None:
            print("  进行差分攻击分析...")
            npcr, uaci = self.differential_analysis(encryptor, plain_image, key_info)
            results['npcr'] = npcr
            results['uaci'] = uaci
            results['npcr_score'] = 1 - abs(npcr - 0.996) / 0.996
            results['uaci_score'] = 1 - abs(uaci - 0.334) / 0.334
        
        # 5. 密钥敏感性分析
        if encryptor is not None and key_info is not None:
            print("  进行密钥敏感性分析...")
            key_npcr, key_uaci = self.key_sensitivity_analysis(
                encryptor, plain_image, key_info
            )
            results['key_npcr'] = key_npcr
            results['key_uaci'] = key_uaci
        
        # 6. 密钥空间
        print("  计算密钥空间...")
        results['key_space'] = self.key_space_analysis()
        
        # 7. 综合评分
        scores = [
            results.get('entropy_score', 0),
            results.get('npcr_score', 0),
            results.get('uaci_score', 0),
            1 - abs(results['mean_correlation'])  # 相关性越低越好
        ]
        results['overall_score'] = np.mean(scores)
        
        return results
    
    def print_report(self, results):
        """
        打印分析报告
        """
        print("\n" + "=" * 60)
        print("图像加密安全性分析报告")
        print("=" * 60)
        
        print("\n【1. 直方图分析】")
        print(f"  直方图均匀性: {results['histogram_uniformity']:.6f}")
        print(f"  卡方值: {results['chi_square']:.2f}")
        
        print("\n【2. 相关性分析】")
        corr = results['correlation']
        print(f"  水平方向: {corr['horizontal']:.6f}")
        print(f"  垂直方向: {corr['vertical']:.6f}")
        print(f"  对角方向: {corr['diagonal']:.6f}")
        print(f"  平均相关系数: {results['mean_correlation']:.6f}")
        
        print("\n【3. 信息熵】")
        print(f"  信息熵: {results['entropy']:.6f} (理想值: 8.0)")
        print(f"  熵评分: {results['entropy_score']:.6f}")
        
        if 'npcr' in results:
            print("\n【4. 差分攻击分析】")
            print(f"  NPCR: {results['npcr']:.6f} (理想值: 0.996)")
            print(f"  UACI: {results['uaci']:.6f} (理想值: 0.334)")
            print(f"  NPCR评分: {results['npcr_score']:.6f}")
            print(f"  UACI评分: {results['uaci_score']:.6f}")
        
        if 'key_npcr' in results:
            print("\n【5. 密钥敏感性分析】")
            print(f"  密钥NPCR: {results['key_npcr']:.6f}")
            print(f"  密钥UACI: {results['key_uaci']:.6f}")
        
        print("\n【6. 密钥空间】")
        print(f"  密钥空间: 2^{results['key_space']:.0f}")
        
        print("\n【7. 综合评分】")
        print(f"  总体评分: {results['overall_score']:.6f}")
        
        print("\n" + "=" * 60)


# 测试代码
if __name__ == "__main__":
    print("=" * 60)
    print("安全性评估指标测试")
    print("=" * 60)
    
    # 创建测试图像
    print("\n1. 创建测试图像...")
    test_img = np.random.randint(0, 256, (256, 256), dtype=np.uint8)
    print(f"   测试图像大小: {test_img.shape}")
    
    # 创建加密图像 (模拟)
    print("\n2. 创建模拟加密图像...")
    encrypted_img = np.random.randint(0, 256, (256, 256), dtype=np.uint8)
    
    # 安全性分析
    print("\n3. 进行安全性分析...")
    analyzer = SecurityAnalyzer()
    
    # 直方图分析
    hist = analyzer.histogram(encrypted_img)
    print(f"   直方图形状: {hist.shape}")
    
    # 相关性分析
    corr = analyzer.correlation_analysis(encrypted_img)
    print(f"   相关系数: {corr}")
    
    # 信息熵
    entropy = analyzer.information_entropy(encrypted_img)
    print(f"   信息熵: {entropy:.4f}")
    
    # NPCR和UACI
    npcr, uaci = analyzer.calculate_npcr_uaci(test_img, encrypted_img)
    print(f"   NPCR: {npcr:.4f}")
    print(f"   UACI: {uaci:.4f}")
    
    # 密钥空间
    key_space = analyzer.key_space_analysis()
    print(f"   密钥空间: 2^{key_space:.0f}")
    
    print("\n" + "=" * 60)
    print("测试完成!")
    print("=" * 60)
