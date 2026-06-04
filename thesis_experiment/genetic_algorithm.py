"""
遗传算法优化模块
用于优化8D超混沌系统的参数，以获得更好的加密性能
"""

import numpy as np
from hyperchaos import HyperChaos8D, verify_hyperchaos
from image_encryption import ImageEncryptor
from security_metrics import SecurityAnalyzer
import copy


class GeneticAlgorithm:
    """
    遗传算法优化器
    用于优化8D超混沌系统的参数 (tau)
    """
    
    def __init__(self, population_size=50, generations=100, 
                 crossover_rate=0.8, mutation_rate=0.1,
                 elitism=0.1, tournament_size=3):
        """
        初始化遗传算法
        
        参数:
            population_size: 种群大小
            generations: 迭代代数
            crossover_rate: 交叉概率
            mutation_rate: 变异概率
            elitism: 精英保留比例
            tournament_size: 锦标赛选择的大小
        """
        self.population_size = population_size
        self.generations = generations
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate
        self.elitism = elitism
        self.tournament_size = tournament_size
        
        # 参数范围 (tau参数的合理范围)
        self.tau_bounds = [
            (1, 50),    # tau1
            (10, 200),  # tau2
            (0.1, 10),  # tau3
            (0.01, 1),  # tau4
            (0.01, 1),  # tau5
            (0.01, 1),  # tau6
            (0.01, 1)   # tau7
        ]
        
        self.best_individual = None
        self.best_fitness_history = []
        self.avg_fitness_history = []
        
    def initialize_population(self):
        """
        初始化种群
        每个个体是一个tau参数向量
        """
        population = []
        for _ in range(self.population_size):
            individual = np.array([
                np.random.uniform(low, high) for low, high in self.tau_bounds
            ])
            population.append(individual)
        return np.array(population)
    
    def evaluate_fitness(self, individual, test_images):
        """
        评估个体的适应度
        
        适应度函数考虑:
        1. 超混沌状态 (必须有至少2个正的Lyapunov指数)
        2. 加密性能 (NPCR, UACI)
        3. 密钥敏感性
        4. 相关性降低程度
        
        参数:
            individual: tau参数向量
            test_images: 测试图像列表
            
        返回:
            适应度值 (越高越好)
        """
        tau = individual
        
        # 1. 验证超混沌状态
        is_hyperchaos, lyapunov = verify_hyperchaos(tau)
        if not is_hyperchaos:
            return 0.0  # 如果不是超混沌，适应度为0
        
        # 计算Lyapunov指数的正数和
        positive_lyapunov_sum = np.sum([le for le in lyapunov if le > 0])
        
        # 2. 评估加密性能
        fitness_components = []
        
        for img in test_images:
            try:
                # 创建加密器
                encryptor = ImageEncryptor(tau=tau)
                
                # 加密图像
                encrypted, key_info = encryptor.encrypt(img)
                
                # 安全性分析
                analyzer = SecurityAnalyzer()
                
                # NPCR和UACI
                npcr, uaci = analyzer.calculate_npcr_uaci(img, encrypted)
                
                # 相关系数
                corr_orig = analyzer.correlation_coefficient(img)
                corr_enc = analyzer.correlation_coefficient(encrypted)
                
                # 信息熵
                entropy = analyzer.information_entropy(encrypted)
                
                # 组合适应度
                # NPCR目标: ~99.6%, UACI目标: ~33.4%
                npcr_score = 1 - abs(npcr - 0.996) / 0.996
                uaci_score = 1 - abs(uaci - 0.334) / 0.334
                
                # 相关性降低
                corr_reduction = (np.mean(corr_orig) - np.mean(corr_enc)) / np.mean(corr_orig)
                
                # 熵 (目标: 接近8)
                entropy_score = entropy / 8.0
                
                # 综合评分
                component_fitness = (npcr_score + uaci_score + corr_reduction + entropy_score) / 4
                fitness_components.append(component_fitness)
                
            except Exception as e:
                fitness_components.append(0.0)
        
        # 平均适应度
        avg_fitness = np.mean(fitness_components) if fitness_components else 0.0
        
        # 加入Lyapunov指数的奖励
        fitness = avg_fitness * (1 + positive_lyapunov_sum * 0.1)
        
        return fitness
    
    def tournament_selection(self, population, fitness_values):
        """
        锦标赛选择
        """
        selected = []
        for _ in range(len(population)):
            # 随机选择tournament_size个个体
            tournament_idx = np.random.choice(len(population), self.tournament_size, replace=False)
            tournament_fitness = [fitness_values[i] for i in tournament_idx]
            # 选择最好的
            winner_idx = tournament_idx[np.argmax(tournament_fitness)]
            selected.append(population[winner_idx].copy())
        return np.array(selected)
    
    def crossover(self, parent1, parent2):
        """
        交叉操作 (模拟二进制交叉 SBX)
        """
        if np.random.random() > self.crossover_rate:
            return parent1.copy(), parent2.copy()
        
        eta = 20  # SBX参数
        
        child1 = np.zeros_like(parent1)
        child2 = np.zeros_like(parent2)
        
        for i in range(len(parent1)):
            if np.random.random() <= 0.5:
                # 进行交叉
                if abs(parent1[i] - parent2[i]) > 1e-14:
                    if parent1[i] < parent2[i]:
                        y1, y2 = parent1[i], parent2[i]
                    else:
                        y1, y2 = parent2[i], parent1[i]
                    
                    beta = 1.0 + (2.0 * (y1 - self.tau_bounds[i][0]) / (y2 - y1))
                    alpha = 2.0 - beta ** (-(eta + 1))
                    
                    rand = np.random.random()
                    if rand <= 1.0 / alpha:
                        beta_q = (rand * alpha) ** (1.0 / (eta + 1))
                    else:
                        beta_q = (1.0 / (2.0 - rand * alpha)) ** (1.0 / (eta + 1))
                    
                    c1 = 0.5 * ((y1 + y2) - beta_q * (y2 - y1))
                    
                    beta = 1.0 + (2.0 * (self.tau_bounds[i][1] - y2) / (y2 - y1))
                    alpha = 2.0 - beta ** (-(eta + 1))
                    
                    if rand <= 1.0 / alpha:
                        beta_q = (rand * alpha) ** (1.0 / (eta + 1))
                    else:
                        beta_q = (1.0 / (2.0 - rand * alpha)) ** (1.0 / (eta + 1))
                    
                    c2 = 0.5 * ((y1 + y2) + beta_q * (y2 - y1))
                    
                    child1[i] = np.clip(c1, self.tau_bounds[i][0], self.tau_bounds[i][1])
                    child2[i] = np.clip(c2, self.tau_bounds[i][0], self.tau_bounds[i][1])
                else:
                    child1[i] = parent1[i]
                    child2[i] = parent2[i]
            else:
                child1[i] = parent1[i]
                child2[i] = parent2[i]
        
        return child1, child2
    
    def mutate(self, individual):
        """
        变异操作 (多项式变异)
        """
        eta_m = 20  # 变异参数
        
        for i in range(len(individual)):
            if np.random.random() <= self.mutation_rate:
                y = individual[i]
                yl, yu = self.tau_bounds[i]
                
                delta1 = (y - yl) / (yu - yl)
                delta2 = (yu - y) / (yu - yl)
                
                rand = np.random.random()
                mut_pow = 1.0 / (eta_m + 1.0)
                
                if rand <= 0.5:
                    xy = 1.0 - delta1
                    val = 2.0 * rand + (1.0 - 2.0 * rand) * (xy ** (eta_m + 1))
                    delta_q = val ** mut_pow - 1.0
                else:
                    xy = 1.0 - delta2
                    val = 2.0 * (1.0 - rand) + 2.0 * (rand - 0.5) * (xy ** (eta_m + 1))
                    delta_q = 1.0 - val ** mut_pow
                
                y = y + delta_q * (yu - yl)
                individual[i] = np.clip(y, yl, yu)
        
        return individual
    
    def optimize(self, test_images, verbose=True):
        """
        运行遗传算法优化
        
        参数:
            test_images: 测试图像列表
            verbose: 是否打印进度
            
        返回:
            最优个体, 最优适应度
        """
        # 初始化种群
        population = self.initialize_population()
        
        for generation in range(self.generations):
            # 评估适应度
            fitness_values = []
            for individual in population:
                fitness = self.evaluate_fitness(individual, test_images)
                fitness_values.append(fitness)
            
            fitness_values = np.array(fitness_values)
            
            # 记录历史
            best_fitness = np.max(fitness_values)
            avg_fitness = np.mean(fitness_values)
            self.best_fitness_history.append(best_fitness)
            self.avg_fitness_history.append(avg_fitness)
            
            # 找到最优个体
            best_idx = np.argmax(fitness_values)
            if self.best_individual is None or fitness_values[best_idx] > self.evaluate_fitness(self.best_individual, test_images):
                self.best_individual = population[best_idx].copy()
            
            if verbose and (generation + 1) % 10 == 0:
                print(f"Generation {generation + 1}/{self.generations}: "
                      f"Best Fitness = {best_fitness:.4f}, Avg Fitness = {avg_fitness:.4f}")
            
            # 精英保留
            elite_count = int(self.elitism * self.population_size)
            elite_indices = np.argsort(fitness_values)[-elite_count:]
            elites = [population[i].copy() for i in elite_indices]
            
            # 选择
            selected = self.tournament_selection(population, fitness_values)
            
            # 交叉和变异
            offspring = []
            for i in range(0, len(selected) - 1, 2):
                child1, child2 = self.crossover(selected[i], selected[i+1])
                offspring.append(self.mutate(child1))
                offspring.append(self.mutate(child2))
            
            # 如果种群大小为奇数，添加最后一个
            if len(selected) % 2 == 1:
                offspring.append(selected[-1].copy())
            
            # 合并精英和后代
            population = np.array(elites + offspring[:self.population_size - elite_count])
        
        # 最终评估
        final_fitness = self.evaluate_fitness(self.best_individual, test_images)
        
        if verbose:
            print(f"\n优化完成!")
            print(f"最优参数 (tau): {self.best_individual}")
            print(f"最优适应度: {final_fitness:.4f}")
        
        return self.best_individual, final_fitness
    
    def get_optimization_history(self):
        """
        获取优化历史
        """
        return {
            'best_fitness': self.best_fitness_history,
            'avg_fitness': self.avg_fitness_history
        }


def create_test_images(count=3, size=128):
    """
    创建测试图像
    """
    images = []
    
    # 随机图像
    for _ in range(count):
        img = np.random.randint(0, 256, (size, size), dtype=np.uint8)
        images.append(img)
    
    # 渐变图像
    gradient = np.zeros((size, size), dtype=np.uint8)
    for i in range(size):
        gradient[i, :] = int(255 * i / size)
    images.append(gradient)
    
    # 棋盘图像
    checkerboard = np.zeros((size, size), dtype=np.uint8)
    for i in range(size):
        for j in range(size):
            if (i // 16 + j // 16) % 2 == 0:
                checkerboard[i, j] = 255
    images.append(checkerboard)
    
    return images


# 测试代码
if __name__ == "__main__":
    print("=" * 60)
    print("遗传算法优化测试")
    print("=" * 60)
    
    # 创建测试图像
    print("\n1. 创建测试图像...")
    test_images = create_test_images(count=3, size=128)
    print(f"   创建了 {len(test_images)} 个测试图像")
    
    # 初始化遗传算法
    print("\n2. 初始化遗传算法...")
    ga = GeneticAlgorithm(
        population_size=30,
        generations=50,
        crossover_rate=0.8,
        mutation_rate=0.1
    )
    
    # 运行优化
    print("\n3. 运行优化...")
    best_tau, best_fitness = ga.optimize(test_images, verbose=True)
    
    # 验证结果
    print("\n4. 验证优化结果...")
    is_hyperchaos, lyapunov = verify_hyperchaos(best_tau)
    print(f"   是否超混沌: {is_hyperchaos}")
    print(f"   Lyapunov指数: {lyapunov}")
    print(f"   正指数个数: {np.sum(lyapunov > 0.01)}")
    
    print("\n" + "=" * 60)
    print("测试完成!")
    print("=" * 60)
