"""
生成实验系统架构图
使用Matplotlib绘制系统架构和模块依赖关系
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np
import os

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False


def draw_rounded_box(ax, x, y, width, height, text, facecolor, edgecolor='black', 
                     fontsize=10, fontcolor='black', alpha=1.0, linewidth=1.5):
    """绘制圆角矩形框"""
    box = FancyBboxPatch((x - width/2, y - height/2), width, height,
                          boxstyle="round,pad=0.02,rounding_size=0.02",
                          facecolor=facecolor, edgecolor=edgecolor, 
                          linewidth=linewidth, alpha=alpha, zorder=2)
    ax.add_patch(box)
    ax.text(x, y, text, ha='center', va='center', fontsize=fontsize, 
            color=fontcolor, fontweight='bold', zorder=3)
    return box


def draw_arrow(ax, x1, y1, x2, y2, color='black', style='->', linewidth=1.5, 
               connectionstyle="arc3,rad=0", label=None, label_offset=(0, 0.02)):
    """绘制箭头"""
    arrow = FancyArrowPatch((x1, y1), (x2, y2),
                            arrowstyle=style, color=color, linewidth=linewidth,
                            connectionstyle=connectionstyle, zorder=1)
    ax.add_patch(arrow)
    if label:
        mx, my = (x1 + x2) / 2 + label_offset[0], (y1 + y2) / 2 + label_offset[1]
        ax.text(mx, my, label, ha='center', va='center', fontsize=8, 
                color=color, style='italic', zorder=4,
                bbox=dict(boxstyle='round,pad=0.1', facecolor='white', 
                         edgecolor='none', alpha=0.8))


def create_architecture_diagram(output_path='results/plots/system_architecture.png'):
    """创建系统整体架构图"""
    
    fig, ax = plt.subplots(1, 1, figsize=(20, 24))
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 24)
    ax.axis('off')
    ax.set_title('8D超混沌图像加密实验系统架构图', fontsize=20, fontweight='bold', 
                 pad=20, color='navy')
    
    # ==================== 主控层 ====================
    main_y = 22.5
    draw_rounded_box(ax, 10, main_y, 5, 1.2, '主控层: main.py\n(6个实验流程编排调度)', 
                     '#1E90FF', '#0047AB', fontsize=12, fontcolor='white', linewidth=2)
    
    # ==================== 实验模块层 ====================
    exp_y = 20.2
    exp_colors = ['#FFD700', '#FFA500', '#FF8C00', '#FF7F50', '#FF6347', '#FF4500']
    exp_labels = ['实验1\n基本加解密', '实验2\n安全性分析', '实验3\nGA优化', 
                  '实验4\nACO优化', '实验5\n算法比较', '实验6\n性能对比']
    exp_x_positions = [2.5, 5.8, 9.1, 12.4, 15.7, 18]
    
    for i, (x, label, color) in enumerate(zip(exp_x_positions, exp_labels, exp_colors)):
        draw_rounded_box(ax, x, exp_y, 2.2, 1.0, label, color, fontsize=9)
    
    # 主控层 -> 实验模块层
    for x in exp_x_positions:
        draw_arrow(ax, 10, main_y - 0.6, x, exp_y + 0.5, '#1E90FF', linewidth=2)
    
    # ==================== 核心层: 8D超混沌系统 ====================
    chaos_y = 17.0
    # 外层容器
    chaos_container = FancyBboxPatch((0.5, chaos_y - 1.3), 6, 2.6,
                                      boxstyle="round,pad=0.02,rounding_size=0.1",
                                      facecolor='#FFE4E1', edgecolor='#DC143C', 
                                      linewidth=2, linestyle='--', zorder=0)
    ax.add_patch(chaos_container)
    ax.text(3.5, chaos_y + 1.0, '核心混沌层: hyperchaos.py', ha='center', va='center',
            fontsize=12, fontweight='bold', color='#8B0000')
    
    draw_rounded_box(ax, 2.0, chaos_y + 0.3, 2.2, 0.8, '8D超混沌系统\nHyperChaos8D', 
                     '#DC143C', '#8B0000', fontsize=9, fontcolor='white')
    draw_rounded_box(ax, 5.0, chaos_y + 0.3, 1.4, 0.8, 'Lyapunov\n指数计算', 
                     '#FA8072', '#8B0000', fontsize=8)
    draw_rounded_box(ax, 2.0, chaos_y - 0.7, 2.2, 0.8, '密钥流生成\n量化处理', 
                     '#FA8072', '#8B0000', fontsize=9)
    draw_rounded_box(ax, 5.0, chaos_y - 0.7, 1.4, 0.8, '超混沌\n状态验证', 
                     '#FA8072', '#8B0000', fontsize=8)
    
    # ==================== 加密层 ====================
    encrypt_y = 17.0
    encrypt_container = FancyBboxPatch((7.0, encrypt_y - 1.3), 6, 2.6,
                                        boxstyle="round,pad=0.02,rounding_size=0.1",
                                        facecolor='#F0FFF0', edgecolor='#228B22', 
                                        linewidth=2, linestyle='--', zorder=0)
    ax.add_patch(encrypt_container)
    ax.text(10.0, encrypt_y + 1.0, '图像加密层: image_encryption.py', ha='center', va='center',
            fontsize=12, fontweight='bold', color='#006400')
    
    draw_rounded_box(ax, 8.5, encrypt_y + 0.3, 2.2, 0.8, 'ImageEncryptor\n(基本加密器)', 
                     '#32CD32', '#006400', fontsize=9, fontcolor='white')
    draw_rounded_box(ax, 11.5, encrypt_y + 0.3, 2.2, 0.8, 'AdvancedEncryptor\n(块级高级加密)', 
                     '#32CD32', '#006400', fontsize=9, fontcolor='white')
    draw_rounded_box(ax, 8.0, encrypt_y - 0.7, 1.8, 0.8, '置乱模块\n(Logistic映射)', 
                     '#90EE90', '#006400', fontsize=8)
    draw_rounded_box(ax, 10.0, encrypt_y - 0.7, 1.8, 0.8, '扩散模块\n(XOR/加法/乘法)', 
                     '#90EE90', '#006400', fontsize=8)
    draw_rounded_box(ax, 12.0, encrypt_y - 0.7, 1.8, 0.8, '块级处理\n自适应强度', 
                     '#90EE90', '#006400', fontsize=8)
    
    # 混沌 -> 加密
    draw_arrow(ax, 3.5, chaos_y - 0.3, 8.5, encrypt_y - 0.3, '#DC143C', 
               linewidth=2, label='生成密钥流')
    
    # ==================== 优化层 ====================
    opt_y = 17.0
    opt_container = FancyBboxPatch((13.5, opt_y - 1.3), 6, 2.6,
                                    boxstyle="round,pad=0.02,rounding_size=0.1",
                                    facecolor='#F3E5F5', edgecolor='#8E24AA', 
                                    linewidth=2, linestyle='--', zorder=0)
    ax.add_patch(opt_container)
    ax.text(16.5, opt_y + 1.0, '优化算法层', ha='center', va='center',
            fontsize=12, fontweight='bold', color='#4A148C')
    
    draw_rounded_box(ax, 15.0, opt_y + 0.3, 2.2, 0.8, '遗传算法 GA\ngenetic_algorithm.py', 
                     '#BA68C8', '#4A148C', fontsize=9, fontcolor='white')
    draw_rounded_box(ax, 17.5, opt_y + 0.3, 2.2, 0.8, '蚁群算法 ACO\nant_colony.py', 
                     '#BA68C8', '#4A148C', fontsize=9, fontcolor='white')
    draw_rounded_box(ax, 15.0, opt_y - 0.7, 1.8, 0.8, '选择/交叉/变异\n(SBX/多项式)', 
                     '#E1BEE7', '#4A148C', fontsize=8)
    draw_rounded_box(ax, 17.5, opt_y - 0.7, 1.8, 0.8, '信息素更新\n轮盘赌/高斯采样', 
                     '#E1BEE7', '#4A148C', fontsize=8)
    
    # 优化 -> 混沌 (验证)
    draw_arrow(ax, 15.0, opt_y + 0.7, 5.0, chaos_y + 0.3, '#BA68C8', 
               linewidth=1.5, label='验证超混沌', connectionstyle="arc3,rad=-0.2")
    # 优化 -> 加密 (评估)
    draw_arrow(ax, 16.2, opt_y - 0.3, 11.5, encrypt_y - 0.3, '#BA68C8', 
               linewidth=1.5, label='评估适应度', connectionstyle="arc3,rad=0.1")
    
    # ==================== 安全评估层 ====================
    eval_y = 13.5
    eval_container = FancyBboxPatch((0.5, eval_y - 1.8), 9, 3.6,
                                     boxstyle="round,pad=0.02,rounding_size=0.1",
                                     facecolor='#FFF3E0', edgecolor='#E65100', 
                                     linewidth=2, linestyle='--', zorder=0)
    ax.add_patch(eval_container)
    ax.text(5.0, eval_y + 1.5, '安全评估层: security_metrics.py', ha='center', va='center',
            fontsize=12, fontweight='bold', color='#BF360C')
    
    eval_items = [
        (1.5, eval_y + 0.5, '直方图分析\n卡方检验'),
        (3.5, eval_y + 0.5, '相关性分析\n(水平/垂直/对角)'),
        (5.5, eval_y + 0.5, '信息熵计算\n(理想值: 8.0)'),
        (1.5, eval_y - 0.8, '差分攻击分析\nNPCR / UACI'),
        (3.5, eval_y - 0.8, '密钥敏感性\n密钥空间分析'),
        (5.5, eval_y - 0.8, '综合评分\n(多指标融合)'),
    ]
    for x, y, text in eval_items:
        draw_rounded_box(ax, x, y, 1.8, 0.9, text, '#FFCC80', '#BF360C', fontsize=8)
    
    draw_rounded_box(ax, 8.0, eval_y, 2.2, 1.0, 'SecurityAnalyzer\n(安全性分析器)', 
                     '#FF9800', '#BF360C', fontsize=9, fontcolor='white')
    
    # 加密 -> 评估
    draw_arrow(ax, 9.0, encrypt_y - 1.3, 8.0, eval_y + 0.5, '#228B22', 
               linewidth=1.5, label='加密结果', connectionstyle="arc3,rad=-0.1")
    # 优化 -> 评估
    draw_arrow(ax, 15.0, opt_y - 1.3, 9.0, eval_y - 0.5, '#BA68C8', 
               linewidth=1.5, label='NPCR/UACI/熵', connectionstyle="arc3,rad=0.15")
    
    # ==================== 性能对比层 ====================
    perf_y = 13.5
    perf_container = FancyBboxPatch((10.5, perf_y - 1.8), 9, 3.6,
                                     boxstyle="round,pad=0.02,rounding_size=0.1",
                                     facecolor='#E3F2FD', edgecolor='#1565C0', 
                                     linewidth=2, linestyle='--', zorder=0)
    ax.add_patch(perf_container)
    ax.text(15.0, perf_y + 1.5, '性能对比层: performance_comparison.py', ha='center', va='center',
            fontsize=12, fontweight='bold', color='#0D47A1')
    
    perf_items = [
        (12.0, perf_y + 0.5, '加密时间\n测量'),
        (14.0, perf_y + 0.5, '解密时间\n测量'),
        (16.0, perf_y + 0.5, '多次平均\n标准差'),
        (12.0, perf_y - 0.8, '默认参数\n基准测试'),
        (14.0, perf_y - 0.8, 'GA优化\n对比分析'),
        (16.0, perf_y - 0.8, 'ACO优化\n加速比'),
    ]
    for x, y, text in perf_items:
        draw_rounded_box(ax, x, y, 1.8, 0.9, text, '#90CAF9', '#0D47A1', fontsize=8)
    
    draw_rounded_box(ax, 18.5, perf_y, 2.2, 1.0, 'PerformanceComparator\n(性能比较器)', 
                     '#2196F3', '#0D47A1', fontsize=9, fontcolor='white')
    
    # 加密 -> 性能
    draw_arrow(ax, 12.0, encrypt_y - 1.3, 14.0, perf_y + 0.5, '#228B22', 
               linewidth=1.5, label='测量时间', connectionstyle="arc3,rad=0.1")
    
    # ==================== 数据流层 ====================
    data_y = 10.0
    data_container = FancyBboxPatch((0.5, data_y - 1.3), 19, 2.6,
                                     boxstyle="round,pad=0.02,rounding_size=0.1",
                                     facecolor='#F5F5F5', edgecolor='#616161', 
                                     linewidth=2, linestyle='--', zorder=0)
    ax.add_patch(data_container)
    ax.text(10.0, data_y + 1.0, '数据流层', ha='center', va='center',
            fontsize=12, fontweight='bold', color='#212121')
    
    data_items = [
        (2.5, data_y, '输入图像\nPNG/JPG', '#C8E6C9'),
        (5.5, data_y, '超混沌参数 τ\n(7个参数)', '#FFCDD2'),
        (8.5, data_y, '初始状态 x₀\n(8维向量)', '#FFCDD2'),
        (11.5, data_y, '置乱密钥\n(Logistic初值)', '#FFF9C4'),
        (14.5, data_y, '密文图像\n(Cipher)', '#BBDEFB'),
        (17.5, data_y, '密钥信息\n(JSON)', '#D1C4E9'),
    ]
    for x, y, text, color in data_items:
        draw_rounded_box(ax, x, y, 2.2, 1.0, text, color, '#424242', fontsize=9)
    
    # 数据流箭头
    draw_arrow(ax, 3.5, data_y + 0.5, 8.5, encrypt_y - 1.3, '#616161', 
               linewidth=1.5, label='明文输入', connectionstyle="arc3,rad=-0.15")
    draw_arrow(ax, 5.5, data_y + 0.5, 3.5, chaos_y - 1.3, '#616161', 
               linewidth=1.5, label='参数', connectionstyle="arc3,rad=0.1")
    draw_arrow(ax, 8.5, data_y + 0.5, 2.0, chaos_y - 1.3, '#616161', 
               linewidth=1.5, label='初态', connectionstyle="arc3,rad=-0.1")
    draw_arrow(ax, 11.5, data_y + 0.5, 10.0, encrypt_y - 1.3, '#616161', 
               linewidth=1.5, label='置乱密钥', connectionstyle="arc3,rad=0.1")
    draw_arrow(ax, 14.5, data_y + 0.5, 12.0, eval_y - 1.8, '#616161', 
               linewidth=1.5, label='密文', connectionstyle="arc3,rad=0.1")
    draw_arrow(ax, 17.5, data_y + 0.5, 18.5, perf_y - 1.8, '#616161', 
               linewidth=1.5, label='密钥', connectionstyle="arc3,rad=-0.1")
    
    # ==================== 输出层 ====================
    output_y = 7.0
    output_container = FancyBboxPatch((0.5, output_y - 1.3), 19, 2.6,
                                       boxstyle="round,pad=0.02,rounding_size=0.1",
                                       facecolor='#E8F5E9', edgecolor='#2E7D32', 
                                       linewidth=2, linestyle='-', zorder=0)
    ax.add_patch(output_container)
    ax.text(10.0, output_y + 1.0, '输出结果层', ha='center', va='center',
            fontsize=12, fontweight='bold', color='#1B5E20')
    
    output_items = [
        (2.5, output_y, '加密图像\nencrypted.png', '#A5D6A7'),
        (5.5, output_y, '解密图像\ndecrypted.png', '#A5D6A7'),
        (8.5, output_y, '安全性报告\nsecurity_analysis.json', '#C8E6C9'),
        (11.5, output_y, '优化结果\nga/aco_optimization.json', '#C8E6C9'),
        (14.5, output_y, '性能报告\nperformance_comparison.json', '#C8E6C9'),
        (17.5, output_y, '可视化图表\n(Matplotlib PNG)', '#A5D6A7'),
    ]
    for x, y, text, color in output_items:
        draw_rounded_box(ax, x, y, 2.2, 1.0, text, color, '#1B5E20', fontsize=9)
    
    # 输出连接
    draw_arrow(ax, 5.0, eval_y - 1.8, 5.5, output_y + 0.5, '#E65100', 
               linewidth=1.5, label='报告', connectionstyle="arc3,rad=0")
    draw_arrow(ax, 15.0, perf_y - 1.8, 11.5, output_y + 0.5, '#1565C0', 
               linewidth=1.5, label='报告', connectionstyle="arc3,rad=0")
    draw_arrow(ax, 10.0, encrypt_y - 1.3, 2.5, output_y + 0.5, '#228B22', 
               linewidth=1.5, label='图像', connectionstyle="arc3,rad=-0.2")
    
    # ==================== 加密流程详解 (底部) ====================
    flow_y = 3.5
    flow_container = FancyBboxPatch((0.5, flow_y - 1.8), 19, 3.6,
                                     boxstyle="round,pad=0.02,rounding_size=0.1",
                                     facecolor='#E8EAF6', edgecolor='#283593', 
                                     linewidth=2, linestyle='-', zorder=0)
    ax.add_patch(flow_container)
    ax.text(10.0, flow_y + 1.5, '加密流程详解', ha='center', va='center',
            fontsize=12, fontweight='bold', color='#1A237E')
    
    flow_steps = [
        (1.8, flow_y, '① 输入\n明文图像', '#C5CAE9'),
        (4.2, flow_y, '② Logistic\n置乱映射', '#9FA8DA'),
        (6.6, flow_y, '③ 像素\n位置重排', '#9FA8DA'),
        (9.0, flow_y, '④ 8D混沌\n序列生成', '#7986CB'),
        (11.4, flow_y, '⑤ 量化\n密钥流', '#7986CB'),
        (13.8, flow_y, '⑥ 像素值\n扩散(XOR)', '#5C6BC0'),
        (16.2, flow_y, '⑦ 密文\n图像输出', '#C5CAE9'),
    ]
    for i, (x, y, text, color) in enumerate(flow_steps):
        draw_rounded_box(ax, x, y, 1.8, 1.0, text, color, '#1A237E', fontsize=8)
        if i < len(flow_steps) - 1:
            next_x = flow_steps[i + 1][0]
            draw_arrow(ax, x + 0.9, y, next_x - 0.9, y, '#283593', linewidth=2)
    
    # 添加解密流程 (虚线)
    flow_y2 = 1.5
    ax.text(10.0, flow_y2 + 0.8, '解密流程: 密文 → 逆扩散 → 逆置乱 → 明文 (使用相同密钥)', 
            ha='center', va='center', fontsize=10, color='#1A237E', style='italic',
            bbox=dict(boxstyle='round,pad=0.3', facecolor='#E8EAF6', edgecolor='#283593'))
    
    # 保存
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"系统架构图已保存: {output_path}")


def create_module_dependency_diagram(output_path='results/plots/module_dependency.png'):
    """创建模块依赖关系图"""
    
    fig, ax = plt.subplots(1, 1, figsize=(16, 12))
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 12)
    ax.axis('off')
    ax.set_title('模块依赖关系图', fontsize=18, fontweight='bold', pad=20, color='navy')
    
    # 模块节点位置
    modules = {
        'main': (8, 10.5),
        'hyperchaos': (4, 8),
        'encrypt': (8, 8),
        'security': (12, 8),
        'ga': (3, 5.5),
        'aco': (6, 5.5),
        'perf': (10, 5.5),
    }
    
    module_info = {
        'main': ('main.py\n主控模块', '#1E90FF', '#0047AB', 'white'),
        'hyperchaos': ('hyperchaos.py\n8D超混沌系统', '#DC143C', '#8B0000', 'white'),
        'encrypt': ('image_encryption.py\n图像加密', '#32CD32', '#006400', 'white'),
        'security': ('security_metrics.py\n安全评估', '#FF9800', '#BF360C', 'white'),
        'ga': ('genetic_algorithm.py\n遗传算法', '#BA68C8', '#4A148C', 'white'),
        'aco': ('ant_colony.py\n蚁群算法', '#BA68C8', '#4A148C', 'white'),
        'perf': ('performance_comparison.py\n性能对比', '#2196F3', '#0D47A1', 'white'),
    }
    
    # 绘制模块
    for key, (x, y) in modules.items():
        text, fc, ec, tc = module_info[key]
        draw_rounded_box(ax, x, y, 2.5, 1.2, text, fc, ec, fontsize=10, fontcolor=tc, linewidth=2)
    
    # 依赖关系
    dependencies = [
        ('main', 'hyperchaos', '#333333', '导入', 0),
        ('main', 'encrypt', '#333333', '导入', 0),
        ('main', 'security', '#333333', '导入', 0),
        ('main', 'ga', '#333333', '导入', 0),
        ('main', 'aco', '#333333', '导入', 0),
        ('main', 'perf', '#333333', '导入', 0),
        ('encrypt', 'hyperchaos', '#DC143C', '调用', -0.15),
        ('ga', 'hyperchaos', '#BA68C8', '验证', -0.1),
        ('ga', 'encrypt', '#BA68C8', '评估', 0.1),
        ('ga', 'security', '#BA68C8', '指标', 0.15),
        ('aco', 'hyperchaos', '#BA68C8', '验证', -0.1),
        ('aco', 'encrypt', '#BA68C8', '评估', 0.1),
        ('aco', 'security', '#BA68C8', '指标', 0.15),
        ('perf', 'encrypt', '#2196F3', '测试', 0),
        ('security', 'hyperchaos', '#FF9800', 'Lyapunov', 0),
    ]
    
    for src, dst, color, label, rad in dependencies:
        x1, y1 = modules[src]
        x2, y2 = modules[dst]
        # 调整起点和终点到框边缘
        if y1 > y2:
            y1 -= 0.6
            y2 += 0.6
        elif y1 < y2:
            y1 += 0.6
            y2 -= 0.6
        if abs(y1 - y2) < 0.1:
            if x1 < x2:
                x1 += 1.25
                x2 -= 1.25
            else:
                x1 -= 1.25
                x2 += 1.25
        
        draw_arrow(ax, x1, y1, x2, y2, color, linewidth=1.5, label=label, 
                   connectionstyle=f"arc3,rad={rad}")
    
    # 第三方库
    libs = {
        'numpy': (2, 3),
        'scipy': (5, 3),
        'matplotlib': (8, 3),
        'PIL': (11, 3),
        'cv2': (14, 3),
    }
    
    for key, (x, y) in libs.items():
        ellipse = mpatches.Ellipse((x, y), 1.5, 0.8, facecolor='#BDBDBD', 
                                    edgecolor='#616161', linewidth=1.5, zorder=2)
        ax.add_patch(ellipse)
        ax.text(x, y, key, ha='center', va='center', fontsize=10, 
                fontweight='bold', color='#333333', zorder=3)
    
    # 库依赖
    lib_deps = [
        ('hyperchaos', 'numpy', '#666666'),
        ('hyperchaos', 'scipy', '#666666'),
        ('encrypt', 'numpy', '#666666'),
        ('encrypt', 'PIL', '#666666'),
        ('encrypt', 'cv2', '#666666'),
        ('ga', 'numpy', '#666666'),
        ('aco', 'numpy', '#666666'),
        ('security', 'numpy', '#666666'),
        ('security', 'scipy', '#666666'),
        ('security', 'cv2', '#666666'),
        ('perf', 'numpy', '#666666'),
        ('perf', 'matplotlib', '#666666'),
        ('main', 'matplotlib', '#666666'),
    ]
    
    for src, dst, color in lib_deps:
        x1, y1 = modules[src]
        x2, y2 = libs[dst]
        # 找到最近的边缘
        if y1 > y2:
            y1 -= 0.6
            y2 += 0.4
        draw_arrow(ax, x1, y1, x2, y2, color, linewidth=1, style='->', 
                   connectionstyle="arc3,rad=0.05")
    
    # 保存
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"模块依赖图已保存: {output_path}")


def create_experiment_flow_diagram(output_path='results/plots/experiment_flow.png'):
    """创建实验流程图"""
    
    fig, ax = plt.subplots(1, 1, figsize=(14, 18))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 18)
    ax.axis('off')
    ax.set_title('实验流程图', fontsize=18, fontweight='bold', pad=20, color='navy')
    
    # 实验流程步骤
    steps = [
        (7, 16.5, '开始', '#E8EAF6', True),
        (7, 15, '实验1: 基本加解密测试\n验证加密算法正确性', '#C8E6C9', False),
        (7, 13.2, '实验2: 安全性分析\n直方图/相关性/熵/NPCR/UACI', '#FFECB3', False),
        (7, 11.4, '实验3: 遗传算法优化\n优化超混沌参数τ', '#E1BEE7', False),
        (7, 9.6, '实验4: 蚁群算法优化\n优化超混沌参数τ', '#E1BEE7', False),
        (7, 7.8, '实验5: 算法比较\nGA vs ACO 结果对比', '#BBDEFB', False),
        (7, 6.0, '实验6: 性能对比\n默认参数 vs 优化参数', '#BBDEFB', False),
        (7, 4.2, '生成报告与可视化\n图表 + JSON数据', '#FFE0B2', False),
        (7, 2.5, '结束', '#E8EAF6', True),
    ]
    
    for i, (x, y, text, color, is_diamond) in enumerate(steps):
        if is_diamond:
            # 菱形
            diamond = plt.Polygon([(x, y+0.6), (x+0.8, y), (x, y-0.6), (x-0.8, y)], 
                                   facecolor=color, edgecolor='#333333', linewidth=2, zorder=2)
            ax.add_patch(diamond)
            ax.text(x, y, text, ha='center', va='center', fontsize=11, fontweight='bold', zorder=3)
        else:
            draw_rounded_box(ax, x, y, 5.5, 1.0, text, color, '#333333', fontsize=10)
        
        # 连接箭头
        if i < len(steps) - 1:
            next_y = steps[i + 1][1]
            if is_diamond:
                draw_arrow(ax, x, y - 0.6, x, next_y + 0.5, '#333333', linewidth=2)
            else:
                draw_arrow(ax, x, y - 0.5, x, next_y + 0.5, '#333333', linewidth=2)
    
    # 侧边说明
    annotations = [
        (11.5, 15, '输入: 测试图像\n输出: 加密/解密图像', '#C8E6C9'),
        (11.5, 13.2, '评估指标:\n熵≈8, NPCR≈99.6%\nUACI≈33.4%', '#FFECB3'),
        (11.5, 11.4, 'GA参数:\n种群30, 代数50\n交叉率0.8', '#E1BEE7'),
        (11.5, 9.6, 'ACO参数:\n蚂蚁20, 迭代50\n蒸发率0.05', '#E1BEE7'),
        (11.5, 7.8, '对比: 适应度/时间\n超混沌验证', '#BBDEFB'),
        (11.5, 6.0, '对比: 加密/解密时间\n加速比分析', '#BBDEFB'),
        (11.5, 4.2, '保存路径:\nresults/ 目录', '#FFE0B2'),
    ]
    
    for x, y, text, color in annotations:
        draw_rounded_box(ax, x, y, 3.0, 1.0, text, color, '#666666', fontsize=8)
        draw_arrow(ax, 9.75, y, 10.0, y, '#666666', linewidth=1, style='-')
    
    # 保存
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"实验流程图已保存: {output_path}")


if __name__ == "__main__":
    print("=" * 60)
    print("生成实验系统架构图")
    print("=" * 60)
    
    os.makedirs('results/plots', exist_ok=True)
    
    print("\n1. 生成系统整体架构图...")
    create_architecture_diagram()
    
    print("\n2. 生成模块依赖关系图...")
    create_module_dependency_diagram()
    
    print("\n3. 生成实验流程图...")
    create_experiment_flow_diagram()
    
    print("\n" + "=" * 60)
    print("所有架构图生成完成!")
    print("结果保存在 results/plots/ 目录中:")
    print("  - system_architecture.png    (系统整体架构图)")
    print("  - module_dependency.png      (模块依赖关系图)")
    print("  - experiment_flow.png        (实验流程图)")
    print("=" * 60)
