# Lecture 05: SIMT, the GPU execution model

**Goal:** understand how one instruction stream drives many threads, and how that differs from scalar and SIMD execution.

![Scalar, SIMD and SIMT execution](../diagrams/05-simd-vs-simt.svg)

*Figure 5. Three execution models. Eight lanes are drawn for SIMT; a real warp has 32.*

## Three models

### Scalar

One instruction operates on one data item. A million additions need a million instructions fetched, decoded and executed.

### SIMD: single instruction, multiple data

One instruction operates on a wide register holding several values. CPU vector extensions work this way: one add instruction adds 4, 8 or 16 pairs of numbers.

SIMD is efficient, and it puts a burden on the software. The width is fixed by the instruction set. Someone, the programmer or the compiler, must pack data into vectors, handle leftover elements, and turn branches into masks. Code written for one width must be rebuilt for another.

### SIMT: single instruction, multiple threads

A GPU groups threads and feeds the whole group one instruction at a time. Each thread has its own registers and logically its own program counter. To the programmer every thread looks independent.

| | SIMD | SIMT |
| --- | --- | --- |
| You write | Vector operations, or loops the compiler can vectorise | Ordinary scalar code for one thread |
| Width visible in the code | Yes | No |
| Branches | Converted to masks by you or the compiler | Handled by the hardware |
| Each element has its own registers | No | Yes |
| Portability across widths | Recompile or rewrite | Unchanged |

SIMT gives SIMD-like efficiency with a thread-like programming model. The hardware, not the programmer, does the grouping.

## Warps

On NVIDIA GPUs the group is called a **warp** and contains 32 threads. The positions within a warp are called lanes, numbered 0 to 31.

When a thread block is placed on an SM, it is divided into warps of consecutive threads:

| Threads of the block | Warp |
| --- | --- |
| 0 to 31 | 0 |
| 32 to 63 | 1 |
| 64 to 95 | 2 |
| ... | ... |

A block of 256 threads is 8 warps. A block of 100 threads is 4 warps, and the last has only 4 active lanes: 28 lanes do nothing. That is one reason block sizes are usually multiples of 32.

The name comes from weaving, where the warp is the set of parallel threads on a loom.

## One cycle in the life of a warp

1. The scheduler picks a warp that is ready.
2. The warp's next instruction is fetched and decoded once.
3. The instruction is executed on all active lanes at the same time, each using its own thread's registers.
4. Each lane's result is written to its own thread's registers.

One fetch and one decode serve 32 threads. That sharing is where the control logic saved in lecture 01 comes from.

## What "lockstep" means

All active lanes of a warp execute the same instruction in the same cycle. They cannot each go their own way. If the threads agree on what to do next, all 32 lanes are productive. If they disagree, because of a branch, some lanes must sit out. Lecture 06 looks at that case.

## The programmer's view and the hardware's view

| You write | The hardware does |
| --- | --- |
| A function for one thread | Runs it on 32 lanes at once |
| `if (x > 0) ... else ...` | Masks lanes per branch |
| A thread index | Lays threads into warps in index order |
| Nothing about warps | Forms and schedules them itself |

The program stays **correct** whatever the hardware does: you never have to know warps exist to get the right answer. But **performance** depends on what the warps are doing. A course on architecture is largely about that gap between the two views.

## Why not just make it SIMD?

A SIMD design would force the code to be written, or compiled, for a fixed width and would make data-dependent branches the software's problem. SIMT keeps the instruction set scalar, lets every thread have its own control flow, and leaves the hardware free to change the warp size or scheduling between generations without breaking programs.

The cost is extra hardware for per-thread state and for handling divergence. For the uniform workloads GPUs target, that cost is small.

## Other vendors

The idea is the same across vendors; the names and sizes differ. AMD calls the group a wavefront. Intel describes its GPUs in terms of SIMD width per hardware thread. Lecture 12 has the table.

## Exercises

1. How many warps does a block of 128 threads form? Of 200 threads? How many lanes are idle in the last warp of the 200-thread block?
2. A kernel runs on 1,000,000 threads in blocks of 256. How many warps is that in total?
3. Rewrite this loop in words as a SIMD programmer would have to handle it, then as a SIMT programmer would: `for (i = 0; i < n; i++) if (a[i] > 0) b[i] = sqrt(a[i]);`
4. Why is one instruction fetch and decode per warp, not per thread, a significant saving?

## Check yourself

- What does each letter of SIMT stand for?
- What is private to a thread, and what is shared by its warp?
- Why are thread-block sizes usually multiples of 32 on NVIDIA GPUs?
