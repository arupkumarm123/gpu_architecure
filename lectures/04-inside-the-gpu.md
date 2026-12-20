# Lecture 04: Inside the GPU

**Goal:** know the main parts of a GPU chip and what a streaming multiprocessor contains.

![GPU chip and one streaming multiprocessor](../diagrams/04-gpu-chip.svg)

*Figure 4. Left: a GPU as a collection of streaming multiprocessors. Right: the parts of one. This is a conceptual model; real layouts, counts and names differ by vendor and generation.*

This course uses NVIDIA's terms because its documentation describes the model most openly. Lecture 12 has a table translating them to other vendors.

## The chip at a glance

| Part | Job |
| --- | --- |
| Host interface | Receives commands and data from the CPU |
| Work distributor | Hands thread blocks to streaming multiprocessors |
| Streaming multiprocessors (SMs) | Do the computation |
| L2 cache | Shared cache between the SMs and device memory |
| Memory controllers | Read and write device memory |
| Fixed-function graphics units | Rasteriser and others; unused by compute work |

NVIDIA's CUDA documentation describes a GPU, for programming purposes, as a collection of SMs organised into groups called graphics processing clusters.

## The streaming multiprocessor

The SM is the unit that is repeated across the chip. A small GPU has a handful; a large one has well over a hundred. More SMs means more work done at once. The same program runs on both, which is why GPU code scales across products without change.

An SM is not one core. It is a small parallel computer:

### Warp schedulers

Threads are executed in groups called **warps** (lecture 05). Each cycle, a scheduler picks a warp that is ready to run and issues its next instruction. An SM holds many warps at once and has a few schedulers choosing among them.

### Register file

Every thread on the SM has its own private registers. With thousands of threads resident, the register file is large. Because every thread's state stays on the chip, switching from one warp to another needs no saving or restoring (lecture 07).

### Arithmetic units

These are the "cores" counted in marketing material: integer units, floating-point units, load/store units, and special-function units for operations such as square root and trigonometry.

Each is really a row of identical circuits, one per lane, driven by a single decoded instruction. One instruction goes in, and the same operation is applied to the data of every thread in the warp.

### L1 cache and shared memory

A block of fast on-chip memory serves two purposes:

- **L1 cache:** an automatic cache for device memory.
- **Shared memory:** memory that a program manages explicitly and that the threads of one thread block use to exchange data.

Lecture 08 covers both.

### Specialised units

Recent GPUs add units for specific workloads: matrix-multiply accelerators for neural networks, ray-tracing units, and texture units for graphics. Lecture 12 returns to them.

## What an SM does not have

Compare this list with the CPU of lecture 01. An SM has:

- no branch predictor of the CPU kind,
- no out-of-order execution machinery,
- little cache per thread.

The area went into more arithmetic lanes and a bigger register file. The SM gets its performance from always having another warp ready, not from making any single thread fast.

## How "cores" are counted

A GPU advertised with thousands of cores has thousands of arithmetic lanes. They are not independent in the way CPU cores are: lanes in the same warp must all execute the same instruction at the same time. Sixteen CPU cores can run sixteen unrelated programs. Thirty-two lanes of a warp run one program on thirty-two pieces of data.

Comparing core counts between a CPU and a GPU is therefore meaningless. Compare measured throughput on your workload.

## Reading a specification sheet

| Item | What it tells you |
| --- | --- |
| Number of SMs (or equivalent) | How many thread blocks run at once |
| Device memory size | The largest problem that fits |
| Memory type and bandwidth | How fast data reaches the SMs; often the real limit |
| Power draw | Cooling and power supply needed |
| Compute capability or feature level | Which software features are supported |
| Matrix or AI accelerator support | Speed on neural-network workloads |

For many workloads, memory bandwidth matters more than the count of arithmetic units, because the units spend their time waiting for data.

## Exercises

1. Look up the specification of any GPU you have access to. Record its number of SMs (or compute units), its memory size and its memory bandwidth.
2. An SM has no out-of-order execution. What does it do instead when a thread must wait for memory?
3. Explain in two sentences why "this GPU has 5,000 cores and this CPU has 16" is not a useful comparison.
4. Why does keeping every thread's registers on the chip require so much storage? Estimate it for 2,000 threads with 32 registers of 32 bits each.

## Check yourself

- Name four parts of a streaming multiprocessor.
- What is shared between the lanes of an arithmetic unit, and what is private to each lane?
- Why can the same program run on a GPU with 10 SMs and one with 150?
