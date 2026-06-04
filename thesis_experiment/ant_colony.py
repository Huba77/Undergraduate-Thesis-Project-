"""
蚁群算法优化模块 (ACO - Ant Colony Optimization)
用于优化8D超混沌系统的参数
"""

import numpy as np
from hyperchaos import HyperChaos8D, verify_hyperchaos
from image_encryption import ImageEncryptor
from security_metrics import SecurityAnalyzer


class AntColonyOptimizer:
    """
    蚁群算法优化器
    用于优化8D超混沌系统的参数 (tau)
    
    将连续参数空间离散化为网格，蚂蚁在网格上搜索
    """
    
    def __init__(self, n_ants=30, n_iterations=100, 
                 evaporation_rate=0.1, alpha=1.0, beta=2.0,
                 Q=100, n_divisions=20):
        """
        初始化蚁群算法
        
        参数:
            n_ants: 蚂蚁数量
            n_iterations: 迭代次数
            evaporation_rate: 信息素蒸发率
            alpha: 信息素重要性因子
            beta: 启发式信息重要性因子
            Q: 信息素强度常数
            n_divisions: 每个维度的离散化份数
        """
        self.n_ants = n_ants
        self.n_iterations = n_iterations
        self.evaporation_rate = evaporation_rate
        self.alpha = alpha
        self.beta = beta
        self.Q = Q
        self.n_divisions = n_divisions
        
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
        
        self.n_params = len(self.tau_bounds)
        
        # 初始化信息素矩阵 (每个维度一个矩阵)
        self.pheromone = []
        for i in range(self.n_params):
            self.pheromone.append(np.ones(n_divisions) * 0.1)
        
        # 历史记录
        self.best_fitness_history = []
        self.avg_fitness_history = []
        self.best_solution = None
        self.best_fitness = -np.inf
    
    def _discretize_to_continuous(self, indices):
        """
        将离散索引转换为连续参数值
        """
        values = []
        for i, idx in enumerate(indices):
            low, high = self.tau_bounds[i]
            # 线性插值
            value = low + (high - low) * idx / (self.n_divisions - 1)
            values.append(value)
        return np.array(values)
    
    def _continuous_to_discretize(self, values):
        """
        将连续参数值转换为离散索引
        """
        indices = []
        for i, val in enumerate(values):
            low, high = self.tau_bounds[i]
            idx = int((val - low) / (high - low) * (self.n_divisions - 1))
            idx = np.clip(idx, 0, self.n_divisions - 1)
            indices.append(idx)
        return np.array(indices)
    
    def _select_next_node(self, pheromone, heuristic):
        """
        根据信息素和启发式信息选择下一个节点
        """
        # 计算概率
        prob = (pheromone ** self.alpha) * (heuristic ** self.beta)
        prob = prob / (np.sum(prob) + 1e-10)
        
        # 轮盘赌选择
        return np.random.choice(len(pheromone), p=prob)
    
    def _construct_solution(self):
        """
        构建一个解 (蚂蚁的一次遍历)
        """
        solution_indices = []
        
        for i in range(self.n_params):
            # 启发式信息 (可以基于问题的先验知识)
            # 这里使用均匀分布作为启发式信息
            heuristic = np.ones(self.n_divisions)
            
            # 选择节点
            node = self._select_next_node(self.pheromone[i], heuristic)
            solution_indices.append(node)
        
        return np.array(solution_indices)
    
    def evaluate_fitness(self, tau, test_images):
        """
        评估解的适应度
        
        与遗传算法相同的适应度函数
        """
        # 1. 验证超混沌状态
        is_hyperchaos, lyapunov = verify_hyperchaos(tau)
        if not is_hyperchaos:
            return 0.0
        
        positive_lyapunov_sum = np.sum([le for le in lyapunov if le > 0])
        
        # 2. 评估加密性能
        fitness_components = []
        
        for img in test_images:
            try:
                encryptor = ImageEncryptor(tau=tau)
                encrypted, key_info = encryptor.encrypt(img)
                
                analyzer = SecurityAnalyzer()
                npcr, uaci = analyzer.calculate_npcr_uaci(img, encrypted)
                corr_orig = analyzer.correlation_coefficient(img)
                corr_enc = analyzer.correlation_coefficient(encrypted)
                entropy = analyzer.information_entropy(encrypted)
                
                npcr_score = 1 - abs(npcr - 0.996) / 0.996
                uaci_score = 1 - abs(uaci - 0.334) / 0.334
                corr_reduction = (np.mean(corr_orig) - np.mean(corr_enc)) / np.mean(corr_orig)
                entropy_score = entropy / 8.0
                
                component_fitness = (npcr_score + uaci_score + corr_reduction + entropy_score) / 4
                fitness_components.append(component_fitness)
                
            except Exception as e:
                fitness_components.append(0.0)
        
        avg_fitness = np.mean(fitness_components) if fitness_components else 0.0
        
        # 加入Lyapunov指数的奖励
        fitness = avg_fitness * (1 + positive_lyapunov_sum * 0.1)
        
        return fitness
    
    def _update_pheromone(self, solutions, fitness_values):
        """
        更新信息素
        """
        # 信息素蒸发
        for i in range(self.n_params):
            self.pheromone[i] *= (1 - self.evaporation_rate)
        
        # 信息素增强
        for solution, fitness in zip(solutions, fitness_values):
            if fitness > 0:
                for i, idx in enumerate(solution):
                    self.pheromone[i][idx] += self.Q * fitness
        
        # 限制信息素范围
        for i in range(self.n_params):
            self.pheromone[i] = np.clip(self.pheromone[i], 0.01, 10.0)
    
    def optimize(self, test_images, verbose=True):
        """
        运行蚁群算法优化
        
        参数:
            test_images: 测试图像列表
            verbose: 是否打印进度
            
        返回:
            最优解, 最优适应度
        """
        for iteration in range(self.n_iterations):
            solutions = []
            fitness_values = []
            
            # 每只蚂蚁构建解
            for ant in range(self.n_ants):
                solution_indices = self._construct_solution()
                solution = self._discretize_to_continuous(solution_indices)
                
                fitness = self.evaluate_fitness(solution, test_images)
                
                solutions.append(solution_indices)
                fitness_values.append(fitness)
                
                # 更新最优解
                if fitness > self.best_fitness:
                    self.best_fitness = fitness
                    self.best_solution = solution.copy()
            
            # 更新信息素
            self._update_pheromone(solutions, fitness_values)
            
            # 记录历史
            self.best_fitness_history.append(self.best_fitness)
            self.avg_fitness_history.append(np.mean(fitness_values))
            
            if verbose and (iteration + 1) % 10 == 0:
                print(f"Iteration {iteration + 1}/{self.n_iterations}: "
                      f"Best Fitness = {self.best_fitness:.4f}, "
                      f"Avg Fitness = {np.mean(fitness_values):.4f}")
        
        if verbose:
            print(f"\n优化完成!")
            print(f"最优参数 (tau): {self.best_solution}")
            print(f"最优适应度: {self.best_fitness:.4f}")
        
        return self.best_solution, self.best_fitness
    
    def get_optimization_history(self):
        """
        获取优化历史
        """
        return {
            'best_fitness': self.best_fitness_history,
            'avg_fitness': self.avg_fitness_history
        }


class ContinuousACO(AntColonyOptimizer):
    """
    连续域蚁群算法 (CACO)
    直接在连续参数空间中进行搜索
    """
    
    def __init__(self, n_ants=30, n_iterations=100, 
                 evaporation_rate=0.1, alpha=1.0, beta=2.0,
                 Q=100, sigma_init=1.0):
        """
        初始化连续域蚁群算法
        
        参数:
            sigma_init: 初始标准差
        """
        super().__init__(n_ants, n_iterations, evaporation_rate, 
                        alpha, beta, Q, n_divisions=20)
        self.sigma_init = sigma_init
        
        # 初始化蚂蚁位置 (高斯分布)
        self.ant_positions = []
        for _ in range(n_ants):
            position = np.array([
                np.random.uniform(low, high) for low, high in self.tau_bounds
            ])
            self.ant_positions.append(position)
        
        # 每个维度的标准差
        self.sigmas = np.ones(self.n_params) * sigma_init
    
    def _sample_new_position(self, best_position, sigma):
        """
        基于最优位置和高斯分布采样新位置
        """
        new_position = best_position + np.random.normal(0, sigma, self.n_params)
        
        # 确保在边界内
        for i in range(self.n_params):
            low, high = self.tau_bounds[i]
            new_position[i] = np.clip(new_position[i], low, high)
        
        return new_position
    
    def optimize(self, test_images, verbose=True):
        """
        运行连续域蚁群算法优化
        """
        for iteration in range(self.n_iterations):
            fitness_values = []
            
            # 评估每只蚂蚁
            for i in range(self.n_ants):
                fitness = self.evaluate_fitness(self.ant_positions[i], test_images)
                fitness_values.append(fitness)
                
                # 更新最优解
                if fitness > self.best_fitness:
                    self.best_fitness = fitness
                    self.best_solution = self.ant_positions[i].copy()
            
            # 更新蚂蚁位置
            for i in range(self.n_ants):
                # 以一定概率向最优解移动
                if np.random.random() < 0.7:
                    self.ant_positions[i] = self._sample_new_position(
                        self.best_solution, self.sigmas
                    )
                else:
                    # 随机探索
                    self.ant_positions[i] = np.array([
                        np.random.uniform(low, high) 
                        for low, high in self.tau_bounds
                    ])
            
            # 减小标准差 (收敛)
            self.sigmas *= (1 - self.evaporation_rate)
            
            # 记录历史
            self.best_fitness_history.append(self.best_fitness)
            self.avg_fitness_history.append(np.mean(fitness_values))
            
            if verbose and (iteration + 1) % 10 == 0:
                print(f"Iteration {iteration + 1}/{self.n_iterations}: "
                      f"Best Fitness = {self.best_fitness:.4f}, "
                      f"Avg Fitness = {np.mean(fitness_values):.4f}")
        
        if verbose:
            print(f"\n优化完成!")
            print(f"最优参数 (tau): {self.best_solution}")
            print(f"最优适应度: {self.best_fitness:.4f}")
        
        return self.best_solution, self.best_fitness


# 测试代码
if __name__ == "__main__":
    print("=" * 60)
    print("蚁群算法优化测试")
    print("=" * 60)
    
    # 创建测试图像
    print("\n1. 创建测试图像...")
    from genetic_algorithm import create_test_images
    test_images = create_test_images(count=3, size=128)
    print(f"   创建了 {len(test_images)} 个测试图像")
    
    # 测试离散ACO
    print("\n2. 测试离散蚁群算法...")
    aco = AntColonyOptimizer(
        n_ants=20,
        n_iterations=50,
        evaporation_rate=0.1
    )
    best_tau_aco, best_fitness_aco = aco.optimize(test_images, verbose=True)
    
    # 测试连续ACO
    print("\n3. 测试连续蚁群算法...")
    caco = ContinuousACO(
        n_ants=20,
        n_iterations=50,
        evaporation_rate=0.05
    )
    best_tau_caco, best_fitness_caco = caco.optimize(test_images, verbose=True)
    
    # 比较结果
    print("\n4. 结果比较...")
    print(f"   离散ACO最优适应度: {best_fitness_aco:.4f}")
    print(f"   连续ACO最优适应度: {best_fitness_caco:.4f}")
    
    print("\n" + "=" * 60)
    print("测试完成!")
    print("=" * 60)
