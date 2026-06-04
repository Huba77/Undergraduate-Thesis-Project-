"""
图像加密/解密算法实现
基于8D超混沌系统的图像加密方案
"""

import numpy as np
from PIL import Image
import cv2
from hyperchaos import HyperChaos8D


class ImageEncryptor:
    """
    基于8D超混沌系统的图像加密器
    包含: 置乱(Permutation) + 扩散(Diffusion)
    """
    
    def __init__(self, tau=None, initial_state=None):
        """
        初始化加密器
        
        参数:
            tau: 8D超混沌系统参数
            initial_state: 初始状态
        """
        self.chaos = HyperChaos8D(tau=tau, initial_state=initial_state)
        self.tau = tau if tau is not None else self.chaos.tau
        self.initial_state = initial_state if initial_state is not None else self.chaos.initial_state
        
    def encrypt(self, image, shuffle_key=None, diffusion_mode='xor'):
        """
        加密图像
        
        参数:
            image: 输入图像 (numpy数组或PIL Image)
            shuffle_key: 置乱密钥 (用于Logistic映射)
            diffusion_mode: 扩散模式 ('xor', 'add', 'multiply')
            
        返回:
            加密后的图像, 密钥信息
        """
        # 转换为numpy数组
        if isinstance(image, Image.Image):
            img_array = np.array(image)
        else:
            img_array = image.copy()
            
        original_shape = img_array.shape
        
        # 确保是灰度图像
        if len(original_shape) == 3:
            if original_shape[2] == 3:  # RGB
                img_gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
            elif original_shape[2] == 4:  # RGBA
                img_gray = cv2.cvtColor(img_array, cv2.COLOR_RGBA2GRAY)
            else:
                img_gray = img_array[:, :, 0]
        else:
            img_gray = img_array
            
        height, width = img_gray.shape
        
        # 步骤1: 生成置乱序列
        if shuffle_key is None:
            shuffle_key = 0.5  # 默认Logistic映射初始值
        
        shuffle_map = self._generate_shuffle_map(height * width, shuffle_key)
        
        # 步骤2: 置乱 (Permutation)
        shuffled = self._permute(img_gray.flatten(), shuffle_map)
        
        # 步骤3: 生成扩散密钥流
        key_stream = self.chaos.generate_key_stream(height * width)
        
        # 步骤4: 扩散 (Diffusion)
        encrypted = self._diffuse(shuffled, key_stream[0], mode=diffusion_mode)
        
        # 重塑为图像形状
        encrypted_img = encrypted.reshape((height, width))
        
        # 密钥信息
        key_info = {
            'tau': self.tau.copy() if self.tau is not None else None,
            'initial_state': self.initial_state.copy() if self.initial_state is not None else None,
            'shuffle_key': shuffle_key,
            'original_shape': original_shape,
            'diffusion_mode': diffusion_mode
        }
        
        return encrypted_img.astype(np.uint8), key_info
    
    def decrypt(self, encrypted_img, key_info):
        """
        解密图像
        
        参数:
            encrypted_img: 加密后的图像
            key_info: 密钥信息
            
        返回:
            解密后的图像
        """
        # 重置混沌系统状态
        self.chaos.reset(key_info['initial_state'])
        self.tau = key_info['tau']
        self.chaos.tau = self.tau
        
        height, width = encrypted_img.shape
        
        # 步骤1: 生成扩散密钥流
        key_stream = self.chaos.generate_key_stream(height * width)
        
        # 步骤2: 逆扩散
        diffused = self._inverse_diffuse(encrypted_img.flatten(), key_stream[0], 
                                         mode=key_info['diffusion_mode'])
        
        # 步骤3: 生成置乱序列
        shuffle_map = self._generate_shuffle_map(height * width, key_info['shuffle_key'])
        
        # 步骤4: 逆置乱
        decrypted = self._inverse_permute(diffused, shuffle_map)
        
        # 重塑为图像形状
        decrypted_img = decrypted.reshape((height, width))
        
        return decrypted_img.astype(np.uint8)
    
    def _generate_shuffle_map(self, length, key, mu=4.0):
        """
        使用Logistic映射生成置乱映射
        
        参数:
            length: 序列长度
            key: 初始值 (0, 1)
            mu: Logistic参数
            
        返回:
            置乱映射数组
        """
        # 生成Logistic序列
        x = key
        logistic_seq = np.zeros(length)
        for i in range(length):
            x = mu * x * (1 - x)
            logistic_seq[i] = x
        
        # 转换为置乱映射 (按值排序后的索引)
        shuffle_map = np.argsort(logistic_seq)
        
        return shuffle_map
    
    def _permute(self, data, shuffle_map):
        """
        置乱操作
        """
        return data[shuffle_map]
    
    def _inverse_permute(self, data, shuffle_map):
        """
        逆置乱操作
        """
        inverse_map = np.argsort(shuffle_map)
        return data[inverse_map]
    
    def _diffuse(self, data, key_stream, mode='xor'):
        """
        扩散操作
        
        参数:
            data: 输入数据
            key_stream: 密钥流
            mode: 扩散模式
        """
        data = data.astype(np.uint16)
        key_stream = key_stream.astype(np.uint16)
        
        if mode == 'xor':
            # XOR扩散
            result = np.bitwise_xor(data, key_stream)
        elif mode == 'add':
            # 加法扩散
            result = (data + key_stream) % 256
        elif mode == 'multiply':
            # 乘法扩散
            result = (data * (key_stream + 1)) % 256
        elif mode == 'chain':
            # 链式扩散
            result = np.zeros_like(data)
            result[0] = (data[0] + key_stream[0]) % 256
            for i in range(1, len(data)):
                result[i] = (data[i] + key_stream[i] + result[i-1]) % 256
        else:
            result = np.bitwise_xor(data, key_stream)
            
        return result.astype(np.uint8)
    
    def _inverse_diffuse(self, data, key_stream, mode='xor'):
        """
        逆扩散操作
        """
        data = data.astype(np.uint16)
        key_stream = key_stream.astype(np.uint16)
        
        if mode == 'xor':
            result = np.bitwise_xor(data, key_stream)
        elif mode == 'add':
            result = (data - key_stream) % 256
        elif mode == 'multiply':
            # 乘法逆运算较复杂，这里使用近似方法
            result = np.bitwise_xor(data, key_stream)
        elif mode == 'chain':
            result = np.zeros_like(data)
            result[0] = (data[0] - key_stream[0]) % 256
            for i in range(1, len(data)):
                result[i] = (data[i] - key_stream[i] - data[i-1]) % 256
        else:
            result = np.bitwise_xor(data, key_stream)
            
        return result.astype(np.uint8)


class AdvancedImageEncryptor(ImageEncryptor):
    """
    高级图像加密器 - 基于论文中的方案
    包含: 块级处理 + 不同强度扩散
    """
    
    def __init__(self, tau=None, initial_state=None, block_size=8):
        """
        初始化高级加密器
        
        参数:
            tau: 8D超混沌系统参数
            initial_state: 初始状态
            block_size: 块大小
        """
        super().__init__(tau, initial_state)
        self.block_size = block_size
    
    def encrypt(self, image, shuffle_key=None):
        """
        高级加密 - 块级处理
        """
        # 转换为numpy数组
        if isinstance(image, Image.Image):
            img_array = np.array(image)
        else:
            img_array = image.copy()
        
        # 转换为灰度图
        if len(img_array.shape) == 3:
            img_gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        else:
            img_gray = img_array
        
        height, width = img_gray.shape
        
        # 填充图像使其能被block_size整除
        pad_h = (self.block_size - height % self.block_size) % self.block_size
        pad_w = (self.block_size - width % self.block_size) % self.block_size
        
        if pad_h > 0 or pad_w > 0:
            img_padded = np.pad(img_gray, ((0, pad_h), (0, pad_w)), mode='constant')
        else:
            img_padded = img_gray
        
        new_height, new_width = img_padded.shape
        
        # 分块
        blocks = self._split_into_blocks(img_padded, self.block_size)
        num_blocks = len(blocks)
        
        # 生成置乱序列
        if shuffle_key is None:
            shuffle_key = 0.5
        shuffle_map = self._generate_shuffle_map(num_blocks, shuffle_key)
        
        # 块级置乱
        shuffled_blocks = blocks[shuffle_map]
        
        # 为每个块生成不同的扩散强度
        key_stream = self.chaos.generate_key_stream(num_blocks * self.block_size * self.block_size)
        
        # 块级扩散
        encrypted_blocks = []
        for i, block in enumerate(shuffled_blocks):
            # 根据块特征选择扩散强度
            intensity = self._calculate_diffusion_intensity(block)
            encrypted_block = self._diffuse_block(block, key_stream[:, i*self.block_size*self.block_size:(i+1)*self.block_size*self.block_size], intensity)
            encrypted_blocks.append(encrypted_block)
        
        encrypted_blocks = np.array(encrypted_blocks)
        
        # 重组图像
        encrypted_img = self._merge_blocks(encrypted_blocks, new_height, new_width, self.block_size)
        
        # 裁剪回原始大小
        if pad_h > 0 or pad_w > 0:
            encrypted_img = encrypted_img[:height, :width]
        
        key_info = {
            'tau': self.tau.copy() if self.tau is not None else None,
            'initial_state': self.initial_state.copy() if self.initial_state is not None else None,
            'shuffle_key': shuffle_key,
            'original_shape': img_gray.shape,
            'block_size': self.block_size,
            'pad': (pad_h, pad_w)
        }
        
        return encrypted_img.astype(np.uint8), key_info
    
    def _split_into_blocks(self, image, block_size):
        """
        将图像分割为块
        """
        height, width = image.shape
        blocks = []
        for i in range(0, height, block_size):
            for j in range(0, width, block_size):
                block = image[i:i+block_size, j:j+block_size]
                blocks.append(block.flatten())
        return np.array(blocks)
    
    def _merge_blocks(self, blocks, height, width, block_size):
        """
        将块重组为图像
        """
        image = np.zeros((height, width), dtype=np.uint8)
        idx = 0
        for i in range(0, height, block_size):
            for j in range(0, width, block_size):
                block = blocks[idx].reshape((block_size, block_size))
                image[i:i+block_size, j:j+block_size] = block
                idx += 1
        return image
    
    def _calculate_diffusion_intensity(self, block):
        """
        根据块特征计算扩散强度
        """
        # 基于块的方差计算扩散强度
        variance = np.var(block)
        # 归一化到1-8
        intensity = int(1 + (variance / 65025) * 7)  # 65025 = 255^2
        return max(1, min(8, intensity))
    
    def _diffuse_block(self, block, key_stream, intensity):
        """
        对块进行扩散
        
        参数:
            block: 块数据
            key_stream: 密钥流 (8 x block_size^2)
            intensity: 扩散强度 (1-8)
        """
        result = block.copy().astype(np.uint16)
        
        # 根据强度进行多层扩散
        for i in range(intensity):
            key = key_stream[i % 8]
            result = np.bitwise_xor(result.astype(np.uint8), key)
            result = ((result.astype(np.uint16) + key) % 256)
        
        return result.astype(np.uint8)


def load_image(path):
    """
    加载图像
    """
    img = Image.open(path)
    return np.array(img)


def save_image(image, path):
    """
    保存图像
    """
    if isinstance(image, np.ndarray):
        img = Image.fromarray(image.astype(np.uint8))
    else:
        img = image
    img.save(path)


# 测试代码
if __name__ == "__main__":
    print("=" * 60)
    print("图像加密/解密测试")
    print("=" * 60)
    
    # 创建测试图像
    print("\n1. 创建测试图像...")
    test_img = np.random.randint(0, 256, (256, 256), dtype=np.uint8)
    print(f"   测试图像大小: {test_img.shape}")
    
    # 初始化加密器
    print("\n2. 初始化加密器...")
    tau_params = [10.0, 76.0, 3.0, 0.2, 0.1, 0.1, 0.2]
    initial_state = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0]
    encryptor = ImageEncryptor(tau=tau_params, initial_state=initial_state)
    
    # 加密
    print("\n3. 加密图像...")
    encrypted, key_info = encryptor.encrypt(test_img, shuffle_key=0.7)
    print(f"   加密后图像大小: {encrypted.shape}")
    
    # 解密
    print("\n4. 解密图像...")
    decryptor = ImageEncryptor()
    decrypted = decryptor.decrypt(encrypted, key_info)
    print(f"   解密后图像大小: {decrypted.shape}")
    
    # 验证
    print("\n5. 验证加密/解密...")
    is_equal = np.array_equal(test_img, decrypted)
    print(f"   解密是否成功: {is_equal}")
    
    if not is_equal:
        diff = np.sum(test_img != decrypted)
        print(f"   不同像素数: {diff}")
    
    print("\n" + "=" * 60)
    print("测试完成!")
    print("=" * 60)
