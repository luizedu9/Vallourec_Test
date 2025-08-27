import simpy
import random

# Parameters
SIMULATION_TIME = 48 * 60 # Total simulation time in minutes
NUM_ATTENDANTS = 3 # Number of attendants available to serve customers
MAX_WAIT_TIME = 15 # Maximum time a customer will wait before abandoning
CUSTOMER_TYPES = ["fast", "medium", "slow"] # Types of customers with different service/arrival rates
CUSTOMER_PROBS = [0.5, 0.3, 0.2] # Probability distribution for each customer type
ARRIVAL_MEAN = {"fast": 2, "medium": 4, "slow": 6} # Mean arrival time for each customer type
SERVICE_MEAN = {"fast": 3, "medium": 5, "slow": 8} # Mean service time for each customer type
PREP_FACTOR = 0.01 # Extra service time factor per customer in queue (preparation overhead)



def customer(env, name, customer_type, attendants, stats, verbose=False):
    """
    Simulates a single customer arriving, waiting for service, possibly 
    receiving service or abandoning if the wait is too long.

    Parameters
    ----------
    env : simpy.Environment
        The simulation environment.
    name : str
        The identifier for the customer.
    customer_type : str
        The type of the customer ("fast", "medium" or "slow").
    attendants : simpy.Resource
        The pool of attendants serving customers.
    stats : dict
        A dictionary to record statistics about customers served, 
        waiting times, service times, and abandonments.
    verbose : bool, optional (default=False)
        If True, prints detailed logs for each customer during each simulation run.
        If False, runs silently and only prints summary statistics for each run.
    """
    arrival_time = env.now
    if verbose:
        print(f"{arrival_time:.2f}: {name} ({customer_type}) arrives.")

    with attendants.request() as request:
        result = yield request | env.timeout(MAX_WAIT_TIME)

        wait_time = env.now - arrival_time
        if request in result:  # Served
            if verbose:
                print(f"{env.now:.2f}: {name} ({customer_type}) starts service after waiting {wait_time:.2f} min")
            
            # Calc service time, and add a penalty when the queue is to long
            base_service_time = random.expovariate(1 / SERVICE_MEAN[customer_type])
            queue_len = len(attendants.queue)
            service_time = base_service_time * (1 + PREP_FACTOR * queue_len)

            yield env.timeout(service_time)
            if verbose:
                print(f"{env.now:.2f}: {name} ({customer_type}) leaves after service of {service_time:.2f} min")
            stats['served_waits'].append(wait_time)
            stats['service_times'].append(service_time)
        else:  # Abandoned
            if verbose:
                print(f"{env.now:.2f}: {name} ({customer_type}) leaves after waiting {wait_time:.2f} min")
            stats['abandoned'].append(wait_time)

def customer_generator(env, attendants, stats, verbose=False):
    """
    Generates customers according to arrival times and assigns them 
    to the simulation environment.

    Parameters
    ----------
    env : simpy.Environment
        The simulation environment.
    attendants : simpy.Resource
        The pool of attendants serving customers.
    stats : dict
        A dictionary to record statistics about customers served, 
        waiting times, service times, and abandonments.
    verbose : bool, optional (default=False)
        If True, prints detailed logs for each customer during each simulation run.
        If False, runs silently and only prints summary statistics for each run.
    """
    i = 0
    while True:
        customer_type = random.choices(CUSTOMER_TYPES, CUSTOMER_PROBS)[0]
        i += 1
        env.process(customer(env, f"Customer{i}", customer_type, attendants, stats, verbose))

        arrival = random.expovariate(1 / ARRIVAL_MEAN[customer_type]) # Calc the time to the next customer arrival
        yield env.timeout(arrival)

def run_simulation(verbose=False):
    """
    Run a single customer-attendant simulation.

    Parameters
    ----------
    verbose : bool, optional (default=False)
        If True, prints detailed logs for each customer during each simulation run.
        If False, runs silently and only prints summary statistics for each run.

    Returns
    -------
    dict
        A dictionary containing aggregated simulation results with keys:
            - "served" (int): Total number of customers served.
            - "avg_wait" (float): Average waiting time (minutes) of served customers.
            - "avg_service" (float): Average service time (minutes).
            - "abandoned" (int): Total number of customers who abandoned.
            - "abandon_rate" (float): Percentage of customers who abandoned.
    """
    env = simpy.Environment()
    attendants = simpy.Resource(env, NUM_ATTENDANTS)

    stats = {
        "served_waits": [],
        "service_times": [],
        "abandoned": []
    }

    env.process(customer_generator(env, attendants, stats, verbose))
    env.run(until=SIMULATION_TIME)

    total_served = len(stats['served_waits'])
    avg_wait = sum(stats['served_waits']) / total_served if total_served else 0
    avg_service = sum(stats['service_times']) / len(stats['service_times']) if stats['service_times'] else 0
    total_abandoned = len(stats['abandoned'])
    total_customers = total_served + total_abandoned
    abandonment_rate = (total_abandoned / total_customers * 100) if total_customers > 0 else 0

    return {
        "served": total_served,
        "avg_wait": avg_wait,
        "avg_service": avg_service,
        "abandoned": total_abandoned,
        "abandon_rate": abandonment_rate
    }

def run_multiple_simulations(n_runs, verbose=False):
    """
    Runs the simulation multiple times and aggregates statistics.

    Parameters
    ----------
    n_runs : int
        The number of simulation replications to perform.
    verbose : bool, optional (default=False)
        If True, prints detailed logs for each customer during each simulation run.
        If False, runs silently and only prints summary statistics for each run.
    """
    results = []
    for i in range(1, n_runs + 1):
        print(f"Simulation {i}/{n_runs}")
        sim_result = run_simulation(verbose=verbose)
        results.append(sim_result)
        if verbose:
            print(f"Served: {sim_result['served']}, "
                f"Avg Wait: {sim_result['avg_wait']:.2f}, "
                f"Avg Service: {sim_result['avg_service']:.2f}, "
                f"Abandoned: {sim_result['abandoned']}, "
                f"Abandonment Rate: {sim_result['abandon_rate']:.2f}%")

    avg_served = sum(r["served"] for r in results) / n_runs
    avg_wait = sum(r["avg_wait"] for r in results) / n_runs
    avg_service = sum(r["avg_service"] for r in results) / n_runs
    avg_abandoned = sum(r["abandoned"] for r in results) / n_runs
    avg_abandon_rate = sum(r["abandon_rate"] for r in results) / n_runs

    print(f"=== Results over {n_runs} runs ===")
    print(f"Number of attendats: {NUM_ATTENDANTS}")
    print(f"Avg customers served: {avg_served:.0f}")
    print(f"Avg waiting time: {avg_wait:.2f} min")
    print(f"Avg service time: {avg_service:.2f} min")
    print(f"Avg abandoned: {avg_abandoned:.2f}")
    print(f"Avg abandonment rate: {avg_abandon_rate:.2f}%")

if __name__ == "__main__":
    run_multiple_simulations(n_runs=100, verbose=False)