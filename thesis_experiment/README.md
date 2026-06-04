# 8D超混沌图像加密实验

基于8D超混沌系统和优化算法（遗传算法、蚁群算法）的图像加密实验。

## 项目结构

```
thesis_experiment/
├── hyperchaos.py           # 8D超混沌系统实现
├── image_encryption.py     # 图像加密/解密算法
├── genetic_algorithm.py    # 遗传算法优化
├── ant_colony.py          # 蚁群算法优化
├── security_metrics.py    # 安全性评估指标
├── main.py               # 主程序
├── requirements.txt      # 依赖项
└── README.md            # 说明文档
```

## 环境要求

### 1. 软件要求

- **Python 3.7+** (推荐 3.8 或更高版本)
- **操作系统**: Windows / macOS / Linux

### 2. 安装Python

如果还没有安装Python，请访问: https://www.python.org/downloads/

安装时请勾选 **"Add Python to PATH"**

### 3. 安装依赖

打开终端(命令行)，进入项目目录，运行:

```bash
pip install -r requirements.txt
```

或者手动安装:

```bash
pip install numpy scipy Pillow opencv-python matplotlib
```

## 快速开始

### 方式1: 运行完整实验 (推荐)

```bash
python main.py
```

这将运行所有5个实验，包括:
1. 基本加密/解密测试
2. 安全性分析
3. 遗传算法优化
4. 蚁群算法优化
5. 算法比较

### 方式2: 使用自定义图像

```bash
python main.py path/to/your/image.jpg
```

### 方式3: 单独运行模块

#### 测试8D超混沌系统
```bash
python hyperchaos.py
```

#### 测试图像加密
```bash
python image_encryption.py
```

#### 测试遗传算法
```bash
python genetic_algorithm.py
```

#### 测试蚁群算法
```bash
python ant_colony.py
```

#### 测试安全性指标
```bash
python security_metrics.py
```

## 实验说明

### 实验1: 基本加密/解密测试

验证加密算法的正确性:
- 加载或创建测试图像
- 使用8D超混沌系统加密
- 解密并验证结果
- 可视化原始/加密/解密图像

**输出**:
- `results/images/encrypted.png` - 加密图像
- `results/images/decrypted.png` - 解密图像
- `results/plots/experiment1_encryption.png` - 可视化结果

### 实验2: 安全性分析

评估加密算法的安全性:
- **直方图分析** - 检查像素分布的均匀性
- **相关性分析** - 计算相邻像素的相关系数
- **信息熵** - 测量图像的随机性
- **差分攻击分析 (NPCR/UACI)** - 测试对微小变化的敏感性
- **密钥敏感性** - 测试密钥微小变化的影响
- **密钥空间** - 计算可能的密钥组合数

**输出**:
- `results/data/security_analysis.json` - 分析数据
- `results/plots/experiment2_histogram.png` - 直方图对比

**理想值参考**:
- 信息熵: ~8.0
- NPCR: ~99.6%
- UACI: ~33.4%
- 相关系数: 接近0

### 实验3: 遗传算法优化

使用遗传算法优化8D超混沌系统的参数(tau):

**适应度函数考虑**:
1. 超混沌状态 (至少2个正的Lyapunov指数)
2. 加密性能 (NPCR, UACI)
3. 相关性降低程度
4. 信息熵

**算法参数**:
- 种群大小: 30
- 迭代代数: 50
- 交叉概率: 0.8
- 变异概率: 0.1

**输出**:
- `results/data/ga_optimization.json` - 优化结果
- `results/plots/experiment3_ga_optimization.png` - 优化过程图

### 实验4: 蚁群算法优化

使用蚁群算法优化8D超混沌系统的参数:

**算法参数**:
- 蚂蚁数量: 20
- 迭代次数: 50
- 信息素蒸发率: 0.05

**输出**:
- `results/data/aco_optimization.json` - 优化结果
- `results/plots/experiment4_aco_optimization.png` - 优化过程图

### 实验5: 算法比较

比较遗传算法和蚁群算法的优化结果:
- 最优适应度对比
- 运行时间对比
- 使用优化参数进行加密测试

**输出**:
- `results/plots/experiment5_comparison.png` - 对比图

## 核心算法说明

### 8D超混沌系统

微分方程组:
```
dx1/dt = τ1 * (x2 - x1) + x4 + x7
dx2/dt = τ2 * x1 - x1*x3 + x4
dx3/dt = -τ3 * x2 - x1*x2 + τ4 * x3
dx4/dt = -τ3 * (x1 + x2) + x5
dx5/dt = -τ4 * x5 + x6
dx6/dt = -τ5 * x1 - τ6 * x6 + τ7 * x8
dx7/dt = τ5 * x6 - x8
dx8/dt = -τ7 * x7
```

**默认参数** (论文推荐值):
- τ1 = 10.0
- τ2 = 76.0
- τ3 = 3.0
- τ4 = 0.2
- τ5 = 0.1
- τ6 = 0.1
- τ7 = 0.2

### 图像加密流程

1. **置乱 (Permutation)**: 使用Logistic混沌映射打乱像素位置
2. **扩散 (Diffusion)**: 使用8D超混沌序列改变像素值
3. **密钥生成**: 从混沌序列生成加密密钥流

### 遗传算法流程

1. **初始化**: 随机生成初始种群
2. **评估**: 计算每个个体的适应度
3. **选择**: 使用锦标赛选择优秀个体
4. **交叉**: 使用SBX交叉产生后代
5. **变异**: 使用多项式变异增加多样性
6. **迭代**: 重复2-5步直到收敛

### 蚁群算法流程

1. **初始化**: 随机放置蚂蚁
2. **构建解**: 每只蚂蚁根据信息素和启发式信息构建解
3. **评估**: 计算每个解的质量
4. **更新信息素**: 根据解的质量更新信息素
5. **迭代**: 重复2-4步直到收敛

## 安全性指标说明

### 1. 直方图均匀性
衡量加密图像像素值的分布均匀程度。值越接近1，分布越均匀。

### 2. 相关系数
衡量相邻像素之间的相关性。加密后的图像相关系数应接近0。

### 3. 信息熵
衡量图像的随机性。8位灰度图像的理想值为8。

### 4. NPCR (像素改变率)
测量明文微小变化时密文的变化率。理想值为99.6%。

### 5. UACI (统一平均变化强度)
测量明文微小变化时密文的平均变化强度。理想值为33.4%。

### 6. 密钥空间
可能的密钥组合数。应大于2^100以保证安全性。

## 常见问题

### Q1: 运行速度慢怎么办?

A: 可以尝试:
- 减少优化算法的种群大小/迭代次数
- 使用更小的测试图像
- 减少差分攻击分析的测试次数

### Q2: 如何修改算法参数?

A: 编辑相应模块中的参数:
- 遗传算法: `genetic_algorithm.py` 中的 `__init__` 方法
- 蚁群算法: `ant_colony.py` 中的 `__init__` 方法
- 8D超混沌: `hyperchaos.py` 中的默认参数

### Q3: 如何保存自己的图像进行测试?

A: 将图像放在项目目录中，然后运行:
```bash
python main.py your_image.jpg
```

### Q4: 如何验证加密结果?

A: 查看 `results/images/decrypted.png`，应该与原始图像几乎相同。

### Q5: 优化算法没有找到超混沌参数?

A: 这是正常现象，因为超混沌条件比较严格。可以尝试:
- 增加迭代次数
- 调整适应度函数中的权重
- 手动设置初始参数范围

## 扩展建议

### 1. 添加更多优化算法
可以添加粒子群优化(PSO)、模拟退火(SA)等算法进行对比。

### 2. 添加更多攻击测试
可以添加噪声攻击、裁剪攻击、压缩攻击等鲁棒性测试。

### 3. 彩色图像加密
可以扩展算法支持RGB彩色图像的加密。

### 4. 并行计算
可以使用多线程或多进程加速优化算法。

## 参考文献

1. Gao, H., Zheng, G., & Gao, T. (2024). A secure image encryption-sharing based on different diffusion intensities by hyper-chaos according to image features. Signal, Image and Video Processing, 18, 8119-8130.

2. 遗传算法相关文献
3. 蚁群算法相关文献
4. 混沌系统相关文献

## 联系方式

如有问题或建议，请与导师联系。

---

**祝实验顺利!**
