# Lecture 08: The memory hierarchy

**Goal:** know the levels of memory a GPU program can use, who can see each, and how fast each is.

![The GPU memory hierarchy](../diagrams/08-memory-hierarchy.svg)

*Figure 9. Memory levels from fastest and smallest to slowest and largest. Widths suggest capacity; they are not to scale.*

## Why a hierarchy

Fast memory is expensive in chip area and can only be small. Large memory is cheap per byte and slow. Every computer therefore stacks several kinds and tries to keep the data in use near the top.

## The levels

| Level | Location | Visible to | Size | Speed | Managed by |
| --- | --- | --- | --- | --- | --- |
| Registers | In the SM | One thread | A few dozen values per thread | Fastest | Compiler |
| Shared memory | In the SM | One thread block | Tens of kilobytes per block | Very fast | Programmer |
| L1 cache | In the SM | Threads on that SM | Similar to shared memory | Very fast | Hardware |
| L2 cache | On the chip | All SMs | Megabytes | Fast | Hardware |
| Device memory | On the card, off-chip | All threads | Gigabytes | Slow | Programmer |
| Host memory | Across PCI Express | Host only | Many gigabytes | Slowest to reach | Programmer |

The sizes are indicative. Check the documentation of a specific GPU for real figures.

## Registers

A kernel's local variables live in registers. They are private to a thread and need no memory access at all.

Registers are not free, though. Every thread resident on an SM needs its own set, so a kernel that uses many registers per thread fits fewer threads on the SM (lecture 07).

## Shared memory

Shared memory is the GPU's most distinctive level. It is:

- **on-chip**, inside the SM, so access is far faster than device memory;
- **shared within one thread block** and invisible to other blocks;
- **explicitly managed**: the programmer decides what to put there and when.

It serves as a scratchpad. A block copies the data it will use repeatedly from device memory into shared memory once, works on it there, and writes the results back. A value that would otherwise be fetched from device memory many times is fetched once.

A CPU has no direct equivalent. On a CPU, the cache is automatic and you can only influence it indirectly. Shared memory is a cache you program by hand.

### Banks

Shared memory is divided into **banks** that can be accessed at the same time. If several lanes of a warp access different addresses that fall in the same bank, the accesses are served one after another. This is called a bank conflict and it costs time. It is a refinement to learn after the basics; many access patterns never trigger it.

## Caches

L1 and L2 work as on a CPU: they keep recently used device-memory data closer to the processors, automatically. On many NVIDIA GPUs the L1 cache and shared memory are carved from the same on-chip storage, so giving more to one leaves less for the other.

GPU caches are small relative to the number of threads they serve. A CPU core may have megabytes of cache to itself. A GPU thread's share is tiny. This is deliberate (lecture 01): the GPU relies on latency hiding (lecture 07) and on regular access patterns (lecture 09) more than on caching.

## Device memory

This is where the data sets live: gigabytes, visible to every thread. It is off the chip, reached through memory controllers, and each access takes far longer than an arithmetic operation.

Two properties define it:

- **Latency is high.** A single access is slow.
- **Bandwidth is very high.** A great many bytes per second can flow, provided the accesses are organised well.

A GPU cannot make one memory access fast. It can make a very large number of them per second, if they arrive in an orderly pattern. Lecture 09 explains what "orderly" means.

Data-centre GPUs use stacked high-bandwidth memory placed right beside the chip to push this figure higher still.

## Host memory

Host memory is not part of the GPU's hierarchy in the usual sense: kernels cannot address it. Data reaches it only by a transfer across the link (lectures 03 and 11). It sits at the bottom of the figure because, from the GPU's point of view, it is the most expensive place for needed data to be.

## Memory-bound and compute-bound

A kernel is limited by one of two things:

| | Compute-bound | Memory-bound |
| --- | --- | --- |
| Limited by | Arithmetic units | Memory bandwidth |
| Typical kernel | Heavy maths per element | Light maths over a large array |
| Example | Evaluating a long formula per element | Adding two arrays |
| Helped by | More or faster arithmetic units | Better access patterns, less data, fewer passes |

Many real kernels are memory-bound. Adding two large arrays does one addition per element and three memory accesses. The adders spend nearly all their time waiting. For such kernels, the GPU's memory bandwidth, not its core count, sets the speed.

## Principles

1. **Keep hot data high in the hierarchy.** Registers first, then shared memory.
2. **Touch device memory as few times as possible.** Read once, work on-chip, write once.
3. **Cross the link to the host as rarely as possible.**
4. **Use less data.** A 4-byte float instead of an 8-byte double halves the traffic.
5. **Combine passes.** One pass that does two things beats two passes over the same array.

## Exercises

1. For each variable, say which level it lives in: a loop counter in a kernel; a 2 GB input array; a 256-element scratch array declared as shared; the same input array before it is sent to the GPU.
2. A stencil reads each input element 7 times. Explain how shared memory reduces device-memory traffic, and by roughly what factor.
3. A kernel computes `c[i] = a[i] + b[i]` on arrays of a billion floats. Is it compute-bound or memory-bound? How many bytes cross between device memory and the SMs?
4. Why does switching from `double` to `float` often speed up a memory-bound kernel by about a factor of two?
5. Why is shared memory visible to one block only, and not to the whole grid? Think about where a block runs.

## Check yourself

- Which levels are on the chip and which are off it?
- How does shared memory differ from a CPU cache?
- What does it mean for a kernel to be memory-bound?
