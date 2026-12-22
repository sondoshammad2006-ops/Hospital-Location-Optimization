# Hospital-Location-Optimization

## The assignment

Given 100 population points with different demand weights and 100 candidate
sites, decide where to build hospitals and how many to build. More hospitals
mean shorter trips for patients, but each one adds construction cost.

The goal is to minimize:

    Cost = sum(weight * distance to nearest hospital) + lambda * (hospitals opened)

Lambda controls how expensive it is to open a hospital.

## How we solved it

1. **Representation:** each solution is a list of 0s and 1s, where 1 means the
   hospital at that site is open. At least one must stay open.
2. **Moves:** a new solution is created by opening or closing one random hospital.
3. **Hill Climbing:** runs for 500 iterations and moves only when the cost drops.
4. **Simulated Annealing:** starts at temperature 1000 and cools by 0.95 each
   step. It sometimes accepts a worse solution, which helps it leave local optima.
5. **Testing:** we ran each algorithm 30 times at lambda = 1, 10, 50, and 100,
   and checked the cost function against a small example solved by hand.

## Results

| Lambda | Hospitals (HC) | Hospitals (SA) | Avg distance (HC) | Avg distance (SA) |
| --- | --- | --- | --- | --- |
| 1 | 54.00 | 58.40 | 5.43 | 5.64 |
| 10 | 39.77 | 43.67 | 5.73 | 5.83 |
| 50 | 26.03 | 27.50 | 6.86 | 6.98 |
| 100 | 19.00 | 20.57 | 8.00 | 8.02 |

HC = Hill Climbing, SA = Simulated Annealing.

- As hospitals became more expensive, both algorithms opened fewer of them and
  patients travelled farther.
- Hill Climbing gave more consistent costs across runs.
- Neither algorithm had the lower average cost at every lambda.
- Simulated Annealing stops after about 270 iterations, when its temperature is
  close to zero, so its runtime is not directly comparable with Hill Climbing.

Locations are generated randomly, so exact results change on every run.

## Run

    pip install matplotlib
    python hospital_location.py

## Authors

Sondos Hammad and Abdullah Murra.
Artificial Intelligence course project, Birzeit University, 2026.
