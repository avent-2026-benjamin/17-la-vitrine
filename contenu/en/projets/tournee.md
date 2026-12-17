## The problem
A small delivery company has to split the day's drops across several vehicles: limited capacity, mandatory breaks, customers who only open at certain hours, rush-hour traffic. By hand you get a route that works, rarely a good one.

## What it does
- A single web page, no server, designed for phones: places, fleet, planning and run sheet.
- Two modes: straight-line, or **by road** with real distances and durations (OpenStreetMap / OSRM).
- Time-of-day traffic, "not before / at the latest" windows, multiple depots, unavailable vehicles (servicing, expired papers).
- CSV export of the run sheet.

![Map of Belgium with two delivery routes drawn along real roads](../../images/tournee-carte.webp)

## How
1. Each customer is attached to the nearest depot.
2. Customers are split across vehicles with the **Clarke & Wright** savings method.
3. Stop order is optimised: nearest neighbour, **2-opt**, **Or-opt**, **3-opt** or **simulated annealing**.
4. Moves and swaps between vehicles, then **large neighbourhood search (LNS)**.

Every cost goes through a full simulation of the route: with traffic and time windows, a move's gain cannot be computed locally. Road matrices are asymmetric, which also changes the 2-opt maths.

## Measured, not assumed
On the **berlin52** benchmark (known optimum: 7,542), a "live lab" shows each algorithm converging step by step:

- nearest neighbour: +19.1%
- 2-opt: +6.9%
- 3-opt: +5.3%
- simulated annealing: +1.5% (and 0.0% on some seeds)

![Lab: simulated annealing reaches the berlin52 optimum](../../images/tournee-labo.webp)

## What I learned
- A benchmark with a known optimum stops you fooling yourself about an algorithm's quality.
- The step-by-step versions of each algorithm are tested to give **exactly** the same result as the direct versions.
- 41 tests (Python and JavaScript), randomness always reproducible from a seed.
