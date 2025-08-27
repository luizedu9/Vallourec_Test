import random
import matplotlib.pyplot as plt
import heapq

class Order(object):
    def __init__(self, id, name, duration, start_time, end_time):
        self.id = id
        self.name = name
        self.duration = duration
        self.start_time = start_time
        self.end_time = end_time

class Task(object):
    def __init__(self, order, duration, start_time, priority):
        self.order = order
        self.duration = duration
        self.start_time = start_time
        self.priority = priority

class GA(object):

    def __init__(self, orders, population_size=100, generations=200, mutation_rate=0.2, elite_rate=0.1, tournament_k=3, setup_time=1):
        self.orders = orders
        self.population_size = population_size
        self.generations = generations
        self.mutation_rate = mutation_rate
        self.elite_rate = elite_rate
        self.tournament_k = tournament_k
        self.setup_time = setup_time

    def initialize_population(self):
        """
        Initialize the GA population with random chromosomes.

        Returns:
            list of list of dict: The population of chromosomes.
                Each chromosome is a list of genes, and each gene is a dict with keys:
                    - 'order_id' (int): The ID of the order/task.
                    - 'priority' (float): Randomly assigned value in [0.0, 1.0] for scheduling.
        """
        population = []
        for _ in range(self.population_size):
            chromossome = []
            for order in self.orders.values():
                chromossome.append({'order_id': order.id, 'priority': random.random()})
            population.append(chromossome)
        return population

    def decode(self, chromosome):
        """
        Decode a chromosome into a feasible schedule of tasks.

        The decoding process:
            1. Tasks are considered in order of their priority in the chromosome.
            2. Tasks can only start after their specified start_time.
            3. If multiple tasks are ready, the one with highest priority is scheduled next.
            4. A setup/preparation time is added between consecutive tasks.
            5. If no tasks are ready at the current time, the machine waits until the next available task.

        Args:
            chromosome (list of dict): A list of genes, where each gene is a dictionary with keys:
                - 'order_id' (int): The ID of the order/task.
                - 'priority' (float): Priority value used to sequence tasks.

        Returns:
            list of Task: The scheduled tasks as Task objects.
        """
        schedule = []
        current_time = 0
        scheduled = [False] * len(chromosome)
        ready = []

        while True:
            
            # Add all tasks to heapq that can start now
            for i, gene in enumerate(chromosome):
                if scheduled[i]:
                    continue
                order = self.orders[gene['order_id']]
                if order.start_time <= current_time:
                    heapq.heappush(ready, (-gene['priority'], i, gene))
                    scheduled[i] = True  # mark as added to heap

            # If no tasks ready, find next start time
            if not ready:
                future_starts = [self.orders[gene['order_id']].start_time for i, gene in enumerate(chromosome) if not scheduled[i]]
                if not future_starts:
                    break  # all tasks already scheduled
                current_time = min(future_starts)
                continue

            # Pop highest priority task
            _, _, gene = heapq.heappop(ready)
            order = self.orders[gene['order_id']]
            
            # Include setup time before starting this task
            start_time = max(current_time + self.setup_time, order.start_time)
            
            task = Task(order=order, duration=order.duration, start_time=start_time, priority=gene['priority'])
            schedule.append(task)
            current_time = start_time + order.duration

        return schedule
    
    def evaluate(self, schedule):
        """
        Evaluate a schedule by calculating its makespan and total lateness.

        Args:
            schedule (list of Task): A list of Task objects representing the scheduled sequence of orders.

        Returns:
            tuple:
                - makespan (float): The total time to complete all tasks.
                - late_tasks (float): The sum of lateness for all tasks that finish after their end_time.
        """
        makespan = 0
        late_tasks = 0
        for task in schedule:
            deadline = task.start_time + task.duration
            makespan = max(makespan, deadline)
            if deadline > task.order.end_time:
                late_tasks += deadline - task.order.end_time
        return makespan, late_tasks
    
    def tournament_select(self, scored_population):
        """
        Select one chromosome from the population using k-tournament selection.

        Args:
            scored_population (list): List of tuples (chromosome, fitness, schedule)

        Returns:
            list[dict]: Selected chromosome.
        """
        contestants = random.sample(scored_population, self.tournament_k)
        contestants.sort(key=lambda x: (x[1][1], x[1][0]))
        return contestants[0][0]

    def crossover(self, parent1, parent2):
        """
        Perform uniform crossover between two parent chromosomes.

        Args:
            parent1 (list[dict]): Parent chromosome 1.
            parent2 (list[dict]): Parent chromosome 2.

        Returns:
            tuple: (child1, child2), the two offspring chromosomes created by crossover.
        """
        child1 = [{'order_id': gene1['order_id'], 'priority': (gene1['priority'] if random.random() < 0.5 else gene2['priority'])} for gene1, gene2 in zip(parent1, parent2)]
        child2 = [{'order_id': gene2['order_id'], 'priority': (gene2['priority'] if random.random() < 0.5 else gene1['priority'])} for gene1, gene2 in zip(parent1, parent2)]
        return child1, child2

    def mutate(self, chromosome):
        """
        Mutate a chromosome by perturbing priorities.

        Args:
            chromosome (list[dict]): A chromosome represented as a list of genes, each being a dict with keys:
                                    - 'order_id' (int)
                                    - 'priority' (float in [0, 1])

        Returns:
            list[dict]: The mutated chromosome.
        """
        for gene in chromosome:
            if random.random() < self.mutation_rate:
                gene['priority'] = min(1.0, max(0.0, gene['priority'] + random.gauss(0, 0.2)))
        return chromosome
    
    def decode_and_evaluate(self, population):
        """
        Decode all chromosomes in the population into schedules and evaluate their fitness.

        Args:
            population (list of list of dict): The GA population, where each chromosome is a list of genes.

        Returns:
            list of tuples: Each tuple corresponds to a chromosome and contains:
                - chromosome (list of dict): The original chromosome.
                - fitness (tuple): A tuple of (makespan, total_lateness).
                - schedule (list of Task): The decoded Task schedule corresponding to this chromosome.
        """
        scored = []
        for chromosome in population:
            schedule = self.decode(chromosome)
            fitness = self.evaluate(schedule)  
            scored.append((chromosome, fitness, schedule))
        return scored

    def run(self):
        """
        Run the Genetic Algorithm to evolve the population and find an optimized schedule.

        The method executes the main GA loop:
            1. Initialize the population randomly.
            2. Decode and evaluate each chromosome to compute its fitness.
            3. For each generation:
                - Sort the population based on fitness (minimize late tasks, then makespan).
                - Preserve elite chromosomes based on elite_rate.
                - Fill the rest of the population using:
                    - Tournament selection
                    - Crossover
                    - Mutation
                - Decode and evaluate the new population.
            4. After all generations, return the best chromosome schedule and its fitness.

        Returns:
            tuple:
                - best_schedule (list of Task): The decoded Task schedule of the best chromosome.
                - best_fitness (tuple): Fitness of the best schedule as (makespan, total_lateness).
        """
        elite_count = int(self.elite_rate * self.population_size)
        population = self.initialize_population()
        scored = self.decode_and_evaluate(population)

        for generation in range(self.generations):
            scored.sort(key=lambda x: (x[1][1], x[1][0]))
            best_fit = scored[0][1]

            # Elitism
            elites = [scored[i][0] for i in range(elite_count)]
            next_population = elites[:]

            while len(next_population) < self.population_size:
                
                # Tournament
                parent1 = self.tournament_select(scored)
                parent2 = self.tournament_select(scored)

                # Crossover
                child1, child2 = self.crossover(parent1, parent2)

                # Mutation
                child1 = self.mutate(child1)
                if len(next_population) < self.population_size:
                    next_population.append(child1)
                child2 = self.mutate(child2)
                if len(next_population) < self.population_size:
                    next_population.append(child2)

            scored = self.decode_and_evaluate(next_population)
            late_tasks = scored[0][1][1]
            makespan = scored[0][1][0]
            print(f"generation {generation+1}/{self.generations}  best: late_tasks={late_tasks}  makespan={makespan}")

        scored.sort(key=lambda x: (x[1][1], x[1][0]))
        _, best_fit, best_schedule = scored[0]
        return best_schedule, best_fit


if __name__ == "__main__":

    def plot_gantt(schedule):
        fig, ax = plt.subplots(figsize=(12, 2))

        for task in schedule:
            finish_time = task.start_time + task.duration
            color = 'darkred' if finish_time > task.order.end_time else 'darkblue'
            ax.barh(0, task.duration, left=task.start_time, color=color, edgecolor='black')
            ax.text(task.start_time + task.duration/2, 0, f"{task.order.name}\nET:{task.order.end_time}", 
                    va='center', ha='center', color='white', fontsize=8, fontweight='bold')

        ax.set_ylim(-0.5, 0.5)
        ax.set_yticks([])
        ax.set_xlabel("Time")
        ax.set_title("Schedule")
        ax.grid(True, axis='x', linestyle='--', alpha=0.5)
        plt.tight_layout()
        plt.show()

    orders_json = [
        {"id": 0, "name": "J0", "duration": 4, "start_time": 0, "end_time": 8},
        {"id": 1, "name": "J1", "duration": 3, "start_time": 5, "end_time": 11},
        {"id": 2, "name": "J2", "duration": 5, "start_time": 0, "end_time": 16},
        {"id": 3, "name": "J3", "duration": 2, "start_time": 4, "end_time": 18},
        {"id": 4, "name": "J4", "duration": 4, "start_time": 1, "end_time": 25},
        {"id": 5, "name": "J5", "duration": 3, "start_time": 3, "end_time": 27},
        {"id": 6, "name": "J6", "duration": 5, "start_time": 5, "end_time": 37},
        {"id": 7, "name": "J7", "duration": 2, "start_time": 0, "end_time": 40},
        {"id": 8, "name": "J8", "duration": 4, "start_time": 2, "end_time": 42},
        {"id": 9, "name": "J9", "duration": 3, "start_time": 1, "end_time": 45}
    ]
    orders= {}
    for order_data in orders_json:
        orders[order_data["id"]] = Order(**order_data)

    ga = GA(orders, population_size=100, generations=100, mutation_rate=0.2, elite_rate=0.1, tournament_k=5, setup_time=1)
    schedule, fitness = ga.run()
    plot_gantt(schedule)