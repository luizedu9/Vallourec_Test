# Operations Research Vallourec Test

## 1 Scheduling Problem

This project implements a **Genetic Algorithm (GA)** to schedule jobs on a single machine, minimizing makespan and total lateness. Each job has a processing time, start time, and deadline.

### Features
- Handles start times and deadlines.
- Includes setup time between tasks.
- Uses elitism, tournament selection, crossover, and mutation.
- Visualizes schedule as a Gantt chart.

### Usage

```python -m venv venv```

```.\venv\Scripts\activate```

```pip install -r requirements.txt```

```python scheduling_problem.py```

Customize parameters in: 
```GA(orders, population_size=100, generations=100, mutation_rate=0.2, elite_rate=0.1, tournament_k=5, setup_time=1)```

## 3 Discrete Event Simulation Challenge

This project implements a discrete event simulation of a café using **SimPy**.  
Customers of different types (`fast`, `medium`, `slow`) arrive randomly, wait for attendants, receive service, or abandon the system if waiting too long.  

### Features
- Can run multiple simulations to get average.
- Multiple attendants serving customers.
- Customer types with different arrival and service rates.
- Preparation overhead.
- Maximum wait time before abandonment.
- Collects statistics: waiting times, service times, abandonments, and abandonment rate.

### Usage

```python -m venv venv```

```.\venv\Scripts\activate```

```pip install -r requirements.txt```

```python discrete_event_simulation_challenge.py```

Customize parameters in: 
```
# Total simulation time in minutes
SIMULATION_TIME = 48 * 60
# Number of attendants available to serve 
NUM_ATTENDANTS = 2 customers
# Maximum time a customer will wait before abandoning
MAX_WAIT_TIME = 15 
# Types of customers with different service/arrival rates
CUSTOMER_TYPES = ["fast", "medium", "slow"] 
# Probability distribution for each customer type
CUSTOMER_PROBS = [0.5, 0.3, 0.2] 
# Mean arrival time for each customer type
ARRIVAL_MEAN = {"fast": 2, "medium": 4, "slow": 6} 
# Mean service time for each customer type
SERVICE_MEAN = {"fast": 3, "medium": 5, "slow": 8} 
# Extra service time factor per customer in queue (preparation overhead)
PREP_FACTOR = 0.01 
```

### Analysis

**Note:** To achieve more accurate results, real data for customer arrival rates, service times and preparation overhead should be used. This simulation uses unrealistic data for demonstration purposes, which is sufficient to illustrate the concepts of simulating a café. 

| Num. Attendants | Avg Customers Served | Avg Waiting Time (min) | Avg Service Time (min) | Avg Abandoned | Avg Abandonment Rate (%) |
| - | - | - | - | - | - |
| 1 | 556 | 7.77 | 4.70 | 289.19 | 34.11 |
| 2 | 817 | 2.73 | 4.62 | 28.37 | 3.33 |
| 3 | 849 | 0.58 | 4.60 | 0.90 | 0.11 |

The simulation run 100 times and for 40 hours for each number of attendants to analyze performance under high load. The results show the effect of a bottleneck when the number of attendants is insufficient to serve demand.


