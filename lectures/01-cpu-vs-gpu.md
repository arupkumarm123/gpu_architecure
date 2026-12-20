# Lecture 01: Two design philosophies

**Goal:** understand why a GPU is built so differently from a CPU, and what each is good at.

![CPU and GPU chip area compared](../diagrams/01-cpu-vs-gpu.svg)

*Figure 1. A schematic view of how the two kinds of chip spend their transistors. Proportions are illustrative, not measured.*

## The same building blocks, a different budget

Both chips are made of the same three things:

| Part | Job |
| --- | --- |
| Arithmetic units | Do the actual computation |
| Control logic | Decide what to do next |
| Cache and memory | Keep data close to where it is used |

What differs is the budget. A chip has a fixed area and a fixed power limit. Every transistor spent on one part is not spent on another.

## What a CPU optimises: latency

A CPU must run any program well, including code full of branches and pointer chasing. Its goal is to finish **one** sequence of instructions as fast as possible. To do that it spends most of its area on things that do no arithmetic at all:

- **Branch prediction:** guess which way an `if` will go and start working before knowing.
- **Out-of-order execution:** reorder instructions to keep busy while waiting for data.
- **Large caches:** keep recently used data on the chip, because main memory is slow.

The result is a small number of very capable cores.

## What a GPU optimises: throughput

A GPU assumes a different kind of work: the same short computation applied to a huge number of independent data items. Under that assumption the expensive CPU machinery is unnecessary:

- If thousands of items run the same code, one piece of control logic can drive many arithmetic units.
- If there is always other work ready, the chip need not predict or reorder. When one group of threads waits for memory, it runs another group (lecture 07).
- Smaller caches are acceptable, because latency is hidden by switching work, not by caching.

The area saved goes into arithmetic units. The result is thousands of simple cores.

## Latency and throughput

| | CPU | GPU |
| --- | --- | --- |
| Measure of success | Time to finish one task | Tasks finished per second |
| Analogy | A sports car: two passengers, very fast | A bus: fifty passengers, slower per trip |
| Best case | Complex, branching, sequential logic | Simple, uniform, independent operations |
| Worst case | Millions of identical small tasks | One long chain of dependent decisions |

Neither is better. Moving two people urgently, take the car. Moving a thousand, the bus wins by a wide margin even though each trip is slower.

## Why GPUs became important

For decades each new chip generation made single cores faster. Around the mid-2000s that stopped: power density became the limit, and clock speeds levelled off. Extra transistors kept arriving, but they could no longer make one core much faster. The industry turned to parallelism: several cores on CPUs, and thousands on GPUs.

At the same time, some of the most valuable workloads turned out to be exactly the uniform, data-parallel kind: graphics first, then scientific simulation, then neural networks, which are mostly large matrix multiplications.

## What makes a workload suit a GPU

1. **Data parallelism.** The same operation on many elements.
2. **Independence.** One element's result does not depend on another's.
3. **Scale.** Enough elements to keep thousands of cores busy.
4. **Regular access.** Data in arrays, read in predictable patterns.
5. **Arithmetic intensity.** Plenty of computation per byte moved.

The rest of the course explains, feature by feature, why the hardware rewards these properties and penalises their absence.

## They work together

A GPU does not replace a CPU. Every system has both. The CPU runs the operating system and the program's control flow, and hands the parallel number-crunching to the GPU. Lecture 03 looks at how they are connected.

## Exercises

1. For each workload, say whether it suits a CPU or a GPU and name the property that decides it: compiling source code; blurring a photograph; parsing JSON; multiplying two large matrices; traversing a linked list; simulating ten million particles.
2. A bus carries 50 people at 60 km/h. A car carries 2 at 180 km/h. For a 60 km trip, compare the time for one person and the time to move 1,000 people with a single vehicle of each kind.
3. Why can a GPU afford smaller caches per core than a CPU? Write two sentences, then check your answer against lecture 07.

## Check yourself

- Name three things a CPU spends chip area on that are not arithmetic.
- What is the difference between latency and throughput?
- Why did the end of single-core speedups make GPUs more attractive?
