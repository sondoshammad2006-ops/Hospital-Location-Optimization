import random
import math
import time
import statistics
import matplotlib.pyplot as plt


# ---------------- Data Generation ----------------

# Random population points
n = 100
population_points = []

for _ in range(n):
    x = random.uniform(0, 100)
    y = random.uniform(0, 100)
    population_points.append((x, y))

# Demand weight of each population point (integer from 1 to 10)
weights = []

for _ in range(n):
    weights.append(random.randint(1, 10))

# Random candidate hospital locations
m = 100
candidate_locations = []

for _ in range(m):
    x = random.uniform(0, 100)
    y = random.uniform(0, 100)
    candidate_locations.append((x, y))


# ---------------- Helper Functions ----------------

def euclidean_distance(p1, p2):
    """Return the Euclidean distance between two points."""
    return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)


def calculate_cost(solution, population_points, weights, candidate_locations, lambda_value):
    """Return weighted travel distance plus the cost of opening hospitals."""
    selected_hospitals = []

    # Collect the locations of all open hospitals (value 1)
    for i in range(len(solution)):
        if solution[i] == 1:
            selected_hospitals.append(candidate_locations[i])

    # A solution with no hospitals is invalid, so give it an infinite cost
    if len(selected_hospitals) == 0:
        return float("inf")

    total_distance_cost = 0

    # Add the weighted distance from each point to its nearest hospital
    for i in range(len(population_points)):
        nearest_distance = euclidean_distance(population_points[i], selected_hospitals[0])

        for hospital in selected_hospitals:
            distance = euclidean_distance(population_points[i], hospital)

            if distance < nearest_distance:
                nearest_distance = distance

        total_distance_cost += weights[i] * nearest_distance

    hospital_cost = lambda_value * len(selected_hospitals)

    return total_distance_cost + hospital_cost


def get_neighbor(solution):
    """Open or close one random hospital, keeping at least one open."""
    neighbor = solution.copy()

    random_index = random.randint(0, len(neighbor) - 1)

    if neighbor[random_index] == 1:
        if sum(neighbor) > 1:
            neighbor[random_index] = 0
    else:
        neighbor[random_index] = 1

    return neighbor


def calculate_average_travel_distance(solution, population_points, candidate_locations):
    """Return the average distance from each point to its nearest open hospital."""
    selected_hospitals = []

    for i in range(len(solution)):
        if solution[i] == 1:
            selected_hospitals.append(candidate_locations[i])

    if len(selected_hospitals) == 0:
        return float("inf")

    total_distance = 0

    for person in population_points:
        nearest_distance = euclidean_distance(person, selected_hospitals[0])

        for hospital in selected_hospitals:
            distance = euclidean_distance(person, hospital)

            if distance < nearest_distance:
                nearest_distance = distance

        total_distance += nearest_distance

    return total_distance / len(population_points)


# ---------------- Hill Climbing ----------------

def hill_climbing(population_points, weights, candidate_locations, lambda_value):
    """Search for good hospital locations, accepting only improving moves."""
    max_iterations = 500

    # Random initial solution
    current_solution = []

    for _ in range(len(candidate_locations)):
        if random.random() < 0.15:
            current_solution.append(1)
        else:
            current_solution.append(0)

    # Make sure at least one hospital is open
    if sum(current_solution) == 0:
        random_index = random.randint(0, len(current_solution) - 1)
        current_solution[random_index] = 1

    current_cost = calculate_cost(current_solution, population_points, weights,
                                  candidate_locations, lambda_value)

    for _ in range(max_iterations):
        neighbor_solution = get_neighbor(current_solution)

        neighbor_cost = calculate_cost(neighbor_solution, population_points, weights,
                                       candidate_locations, lambda_value)

        # Move only if the neighbor is better
        if neighbor_cost < current_cost:
            current_solution = neighbor_solution
            current_cost = neighbor_cost

    return current_solution, current_cost


# ---------------- Simulated Annealing ----------------

def simulated_annealing(population_points, weights, candidate_locations, lambda_value):
    """Search for good hospital locations, sometimes accepting worse moves."""
    # Initial temperature and cooling rate
    T = 1000.0
    alpha = 0.95
    max_iterations = 500

    # Random initial solution with at least one open hospital
    current_solution = []

    for _ in range(len(candidate_locations)):
        if random.random() < 0.15:
            current_solution.append(1)
        else:
            current_solution.append(0)

    if sum(current_solution) == 0:
        random_index = random.randint(0, len(current_solution) - 1)
        current_solution[random_index] = 1

    current_cost = calculate_cost(current_solution, population_points, weights,
                                  candidate_locations, lambda_value)

    best_solution = current_solution.copy()
    best_cost = current_cost

    for _ in range(max_iterations):
        neighbor_solution = get_neighbor(current_solution)

        neighbor_cost = calculate_cost(neighbor_solution, population_points, weights,
                                       candidate_locations, lambda_value)

        delta_e = neighbor_cost - current_cost

        # Always accept a better solution
        if delta_e < 0:
            current_solution = neighbor_solution
            current_cost = neighbor_cost
        else:
            # Accept a worse solution with probability exp(-delta_e / T)
            acceptance_probability = math.exp(-delta_e / T)

            if random.random() < acceptance_probability:
                current_solution = neighbor_solution
                current_cost = neighbor_cost

        if current_cost < best_cost:
            best_solution = current_solution.copy()
            best_cost = current_cost

        # Cool down, and stop early once the temperature is close to zero
        T = T * alpha

        if T < 0.001:
            break

    return best_solution, best_cost


# ---------------- Results: Simulated Annealing ----------------

lambda_values = [1, 10, 50, 100]

print("--- Simulated Annealing Results ---")

for l_val in lambda_values:
    costs = []
    runtimes = []
    hospitals = []
    travel_distances = []

    for _ in range(30):
        start_time = time.time()

        best_sol, best_c = simulated_annealing(population_points, weights,
                                               candidate_locations, l_val)

        avg_distance = calculate_average_travel_distance(best_sol, population_points,
                                                         candidate_locations)

        end_time = time.time()

        costs.append(best_c)
        runtimes.append(end_time - start_time)
        hospitals.append(sum(best_sol))
        travel_distances.append(avg_distance)

    print(f"\nLambda = {l_val}")
    print(f"Average Cost = {statistics.mean(costs):.2f}")
    print(f"Stability = {statistics.stdev(costs):.2f}")
    print(f"Average Hospitals = {statistics.mean(hospitals):.2f}")
    print(f"Average Travel Distance = {statistics.mean(travel_distances):.2f}")
    print(f"Average Runtime = {statistics.mean(runtimes):.4f} sec")


# ---------------- Results: Hill Climbing ----------------

print("\n--- Hill Climbing Results ---")

for l_val in lambda_values:
    costs = []
    runtimes = []
    hospitals = []
    travel_distances = []

    for _ in range(30):
        start_time = time.time()

        best_sol, best_c = hill_climbing(population_points, weights,
                                         candidate_locations, l_val)

        avg_distance = calculate_average_travel_distance(best_sol, population_points,
                                                         candidate_locations)

        end_time = time.time()

        costs.append(best_c)
        runtimes.append(end_time - start_time)
        hospitals.append(sum(best_sol))
        travel_distances.append(avg_distance)

    print(f"\nLambda = {l_val}")
    print(f"Average Cost = {statistics.mean(costs):.2f}")
    print(f"Stability = {statistics.stdev(costs):.2f}")
    print(f"Average Hospitals = {statistics.mean(hospitals):.2f}")
    print(f"Average Travel Distance = {statistics.mean(travel_distances):.2f}")
    print(f"Average Runtime = {statistics.mean(runtimes):.4f} sec")


# ---------------- Visualization ----------------

def plot_algorithm_solutions(algorithm_function, algorithm_name, lambda_values):
    """Plot the selected hospitals for each lambda value."""
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    axes = axes.flatten()

    x_pop = [p[0] for p in population_points]
    y_pop = [p[1] for p in population_points]

    x_can = [c[0] for c in candidate_locations]
    y_can = [c[1] for c in candidate_locations]

    for index, l_val in enumerate(lambda_values):
        best_sol, best_c = algorithm_function(population_points, weights,
                                              candidate_locations, l_val)

        selected_x = []
        selected_y = []

        for i in range(len(best_sol)):
            if best_sol[i] == 1:
                selected_x.append(candidate_locations[i][0])
                selected_y.append(candidate_locations[i][1])

        ax = axes[index]

        ax.scatter(x_pop, y_pop, s=35, label="Population")
        ax.scatter(x_can, y_can, s=35, alpha=0.35, label="Candidate")
        ax.scatter(selected_x, selected_y, marker="*", s=180, color="green", label="Selected")

        ax.set_title(f"Lambda = {l_val}", fontsize=10)
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 100)
        ax.grid(True, alpha=0.2)
        ax.legend(fontsize=8, loc="upper right")

    fig.suptitle(f"{algorithm_name} Results", fontsize=16)
    fig.tight_layout(rect=[0, 0, 1, 0.95])

    plt.show()


plot_algorithm_solutions(simulated_annealing, "Simulated Annealing", lambda_values)
plot_algorithm_solutions(hill_climbing, "Hill Climbing", lambda_values)
