# Lecture 07: Scheduling and latency hiding

**Goal:** understand how a GPU stays busy while memory is slow, and why it wants many more threads than it has cores.

![Warp scheduling timeline](../diagrams/07-warp-scheduling.svg)

*Figure 7. Four warps on one SM. Each runs briefly and then waits for memory. The bottom row shows the SM is busy in every time slot.*

## The problem: memory is slow

Fetching a value from device memory takes a long time compared with an arithmetic operation: on the order of hundreds of cycles against a few. A thread that reads memory and then waits is doing nothing useful for most of its life.

## Two ways to deal with it

**The CPU way.** Make each access fast on average with large caches and prefetching, and find other instructions from the same program to run in the meantime with out-of-order execution. This is effective and costs a great deal of chip area per core.

**The GPU way.** Do not make the wait shorter. Do something else during it. When a warp issues a memory request, the scheduler picks a different warp that is ready and runs that. By the time it comes back to the first warp, the data has arrived.

This is **latency hiding**. No individual thread gets faster. The hardware just never sits idle.

## Why switching is free

On a CPU, switching between threads means saving one thread's registers and loading another's, which takes time.

On a GPU, every thread resident on the SM has its own registers in the register file for its whole lifetime (lecture 04). Nothing is saved or restored. Switching warps means selecting a different warp's instruction on the next cycle. NVIDIA's documentation states that because each warp's execution context is kept on-chip, switching between contexts has no cost.

That is what makes switching every cycle practical.

## The arithmetic of latency hiding

Suppose a warp computes for 1 time slot and then waits 3 slots for memory, as in Figure 7.

| Warps resident on the SM | Fraction of time the SM is busy |
| --- | --- |
| 1 | 25% |
| 2 | 50% |
| 3 | 75% |
| 4 or more | 100% |

With one warp the SM is idle three-quarters of the time. With four it is always busy. The total work done per second has quadrupled, and no thread ran any faster.

In general, to stay busy the SM needs roughly

```
(compute time + wait time) / compute time
```

warps. The more a kernel waits on memory relative to computing, the more warps it needs.

This is why GPU programs launch far more threads than there are arithmetic lanes. Oversubscription is not waste; it is how the machine works.

## Warp states

| State | Meaning |
| --- | --- |
| Running | Selected this cycle; executing an instruction |
| Ready | Could run; waiting to be chosen |
| Waiting | Blocked on memory, a barrier, or a long operation |

The scheduler chooses among ready warps each cycle. If none is ready, the SM idles for that cycle.

## Occupancy

How many warps can an SM hold? It is limited by fixed resources.

![Occupancy limited by SM resources](../diagrams/12-occupancy.svg)

*Figure 8. Each thread block placed on an SM takes a share of several fixed resources. The scarcest one sets the limit.*

| Resource | Used by |
| --- | --- |
| Register file | Every thread, in proportion to the registers the kernel needs |
| Shared memory | Every block, in proportion to what the kernel declares |
| Warp and block slots | A fixed maximum per SM |

**Occupancy** is the number of warps resident on an SM divided by the maximum it could hold. A kernel that uses many registers per thread, or a large shared-memory array per block, fits fewer blocks and has lower occupancy.

In Figure 8, registers and warp slots would allow four blocks. Shared memory allows only two. So two blocks run.

## Occupancy is a means, not a goal

Higher occupancy gives the scheduler more warps to choose from, which helps hide latency. It does not always give more speed:

- A kernel that does mostly arithmetic and little memory access needs few warps to stay busy.
- Past the point where the SM is always busy, extra warps add nothing and compete for cache.
- Using more shared memory per block lowers occupancy and can still be a net win, if it removes slow memory accesses.

Treat occupancy as one diagnostic among several. The measure that matters is run time.

## A different goal from a CPU scheduler

| | CPU (operating system) scheduler | GPU warp scheduler |
| --- | --- | --- |
| Switches | Thousands of times per second | Potentially every cycle |
| Cost of a switch | Significant | None |
| Goal | Fairness and responsiveness | Keep arithmetic units busy |
| Implemented in | Software | Hardware |

## Putting lectures 05 to 07 together

- A warp runs one instruction on 32 lanes (lecture 05).
- If the lanes disagree, some are masked and time is lost (lecture 06).
- While a warp waits for memory, another runs (this lecture).

Good throughput needs all three to go well: full warps, little divergence, and enough ready warps.

## Exercises

1. A warp computes for 2 slots and waits for 10. How many warps keep the SM fully busy? What is the SM's utilisation with 3 warps?
2. Kernel A uses 16 registers per thread and kernel B uses 64. Other things equal, which reaches higher occupancy, and by roughly what factor?
3. A kernel does only arithmetic on values already in registers. Does it benefit from high occupancy? Why?
4. Explain why switching warps costs nothing on a GPU and why the same is not true for threads on a CPU.
5. A block declares a large shared-memory array, which halves occupancy and also halves the number of slow memory reads. Could this be faster overall? What would you measure to find out?

## Check yourself

- What does "latency hiding" mean?
- Why does a GPU want many more threads than it has arithmetic lanes?
- Name two resources that limit occupancy.
