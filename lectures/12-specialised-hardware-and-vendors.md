# Lecture 12: Specialised hardware, vendors and trends

**Goal:** know what modern GPUs add beyond general-purpose cores, translate terms between vendors, and see where the architecture is heading.

This lecture was written in December 2026. Products change quickly: use it for the concepts and check current sources for specifics.

## Beyond general-purpose lanes

The SM of lecture 04 runs any program. Some operations are so common and so valuable that dedicated hardware pays for itself.

### Matrix accelerators

Neural networks spend most of their time multiplying matrices. A general-purpose lane does one multiply-add per instruction. A matrix unit performs a small matrix multiply-accumulate as a single operation, using far less energy per result.

NVIDIA introduced these as "tensor cores" in 2017. Other vendors have equivalents. They are the main reason GPU performance on AI workloads has grown faster than the count of general-purpose cores.

They work best at reduced precision.

### Mixed precision

| Format | Bits | Typical use |
| --- | --- | --- |
| Double precision | 64 | Scientific computing that needs it |
| Single precision | 32 | Graphics; most numerical work |
| Half precision | 16 | Neural-network training and inference |
| 8-bit integer and smaller | 8 or fewer | Inference with quantised models |

Fewer bits means less memory traffic (lecture 08) and cheaper arithmetic. Neural networks tolerate low precision well. "Mixed precision" keeps most of a computation in a small format and uses a larger one only where accuracy demands it.

### Ray-tracing units

Ray tracing asks which triangle a ray hits first. That means walking a tree, which is irregular, branch-heavy work: exactly what general-purpose GPU lanes do badly (lecture 06). Dedicated units, introduced on consumer GPUs in 2018, do the tree traversal and intersection tests in hardware.

### Graphics and media units

Texture units sample images with filtering. The rasteriser turns triangles into pixels (lecture 02). Video encode and decode blocks handle compressed video. Compute programs can use some of these, such as texture sampling for interpolation.

## The pattern

| | General-purpose lanes | Specialised units |
| --- | --- | --- |
| Runs | Any program | One kind of operation |
| Efficiency on that operation | Baseline | Much higher |
| Usefulness elsewhere | Full | None |

This is the same trade that separates a GPU from a CPU (lecture 01), applied one level further down: give up generality for throughput on work that matters.

## Vendor vocabulary

The concepts in this course apply to every GPU. The names do not.

| Concept | NVIDIA | AMD | Intel | Portable APIs (OpenCL, SYCL) |
| --- | --- | --- | --- | --- |
| Repeated compute unit | Streaming multiprocessor (SM) | Compute unit (CU) | Xe-core | |
| Lockstep group of threads | Warp | Wavefront | SIMD width of a hardware thread | Sub-group |
| Group sharing fast memory | Thread block | | | Work-group |
| One thread | Thread | | | Work-item |
| Fast per-group memory | Shared memory | Local data share | | Local memory |
| Function run by every thread | Kernel | | | Kernel |
| Native programming platform | CUDA | ROCm, HIP | oneAPI | |

Blank cells mean the vendor mostly uses the portable term. Group sizes differ: NVIDIA's warp is 32 threads; other vendors use other sizes, and some support more than one.

Apple, Arm, Qualcomm and Imagination design GPUs for system-on-chip products. These share memory with the CPU and usually use tile-based rendering (lecture 02).

## Is a GPU the right tool?

```mermaid
flowchart TD
    A[A slow computation] --> B{Is most of the time in a part<br/>that repeats one operation<br/>over many elements?}
    B -- no --> CPU1[Stay on the CPU.<br/>Improve the algorithm.]
    B -- yes --> C{Are the elements independent,<br/>or combinable by a reduction?}
    C -- no --> CPU2[Hard to parallelise.<br/>Look for a different algorithm.]
    C -- yes --> D{Is there enough work<br/>to outweigh the transfer?}
    D -- no --> CPU3[Stay on the CPU.<br/>Use its vector instructions and cores.]
    D -- yes --> E{Does a tuned library<br/>already do this?}
    E -- yes --> LIB[Use the library.]
    E -- no --> F{Is the data regular:<br/>arrays, grids, dense matrices?}
    F -- yes --> GPU1[Good GPU candidate.<br/>Write a kernel.]
    F -- no --> GPU2[Possible, but harder.<br/>Restructure the data first.]
```

*Figure 14. A decision path that applies the course's ideas.*

Each question comes from a lecture: the share of time (lecture 01, Amdahl's law is exercise 4 below), independence (lecture 10), transfer cost (lectures 03 and 11), regularity (lectures 06 and 09).

## Trends

**Memory is the constraint.** Arithmetic capability has grown faster than memory bandwidth and capacity. More and more workloads are limited by how fast data reaches the cores and by how much fits on the device. Hence stacked high-bandwidth memory, larger caches and ever more attention to data movement.

**Power is the other constraint.** A data-centre GPU draws hundreds of watts. Performance per watt decides what is deployed. Specialised units and low-precision arithmetic are, above all, energy savers.

**Specialisation continues.** Each generation gives more area to matrix units and similar blocks.

**Scale-out.** The largest workloads use thousands of GPUs. The network between them becomes part of the architecture, and the cost of communication between devices is the limiting factor.

**Tighter CPU-GPU integration.** Shared-memory systems-on-chip are moving up from phones to laptops and workstations, removing the transfer cost for many users.

**Alternatives for AI.** Dedicated AI accelerators drop general-purpose capability entirely. Whether they displace GPUs depends on how much flexibility future workloads need.

## The ideas to keep

If you remember only a few things from this course:

1. A GPU trades single-task latency for throughput (lecture 01).
2. It executes threads in lockstep groups; disagreement within a group wastes lanes (lectures 05 and 06).
3. It hides slow memory by switching between many groups at no cost (lecture 07).
4. Memory, not arithmetic, usually sets the speed; access patterns and data layout decide how much of the bandwidth you get (lectures 08 and 09).
5. The link to the host is the narrowest part; cross it rarely (lectures 03 and 11).
6. The rules of GPU programming are consequences of the hardware (lecture 10).

## Further study

- NVIDIA, [CUDA Programming Guide](https://docs.nvidia.com/cuda/cuda-programming-guide/01-introduction/programming-model.html): the programming model and its hardware model.
- Hennessy and Patterson, *Computer Architecture: A Quantitative Approach*: the chapter on data-level parallelism covers vector, SIMD and GPU architectures.
- Hwu, Kirk and El Hajj, *Programming Massively Parallel Processors*: architecture from the programmer's side.
- Aamodt, Fung and Rogers, *General-Purpose Graphics Processor Architectures*: a research-level survey.
- Vendor architecture white papers, published with each GPU generation.

## Exercises

1. Why is ray tracing a poor fit for general-purpose GPU lanes? Refer to lectures 06 and 09.
2. A model's weights are converted from 32-bit to 16-bit floats. Name two separate reasons it may run faster.
3. Translate into AMD's and OpenCL's terms: "a thread block's warps share the SM's shared memory".
4. A program spends 60% of its time in a data-parallel loop. Using Amdahl's law, `speedup = 1 / ((1 − p) + p / s)`, find the overall speedup if a GPU makes the loop 20 times faster. What is the limit as `s` grows without bound?
5. Take a computation from your own work through Figure 14. Where does it end up, and which question decided it?
6. Pick one trend from this lecture and find one recent product announcement that illustrates it.

## Check yourself

- What does a matrix accelerator do that a general-purpose lane does not?
- What is the AMD term for a warp, and the OpenCL term for a thread block?
- Which two physical constraints shape current GPU design the most?
