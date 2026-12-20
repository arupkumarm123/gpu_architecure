# Lecture 10: From program to hardware

**Goal:** connect the programming model (grids, blocks, threads) to the hardware (GPU, SMs, warps, lanes).

![Software constructs mapped to hardware](../diagrams/10-software-to-hardware.svg)

*Figure 11. Each level of the programming model corresponds to a level of the hardware.*

## The programming model

A GPU program is organised in three levels:

| Level | What it is | Chosen by |
| --- | --- | --- |
| Thread | One execution of the kernel function | |
| Thread block | A group of threads that can share memory and synchronise | Programmer: block size |
| Grid | All the blocks of one launch | Programmer: number of blocks |

The programmer writes code for one thread and chooses how many threads to create and how to group them.

## The mapping

| Software | Hardware | Rule |
| --- | --- | --- |
| Grid | The whole GPU | Blocks are distributed across all SMs |
| Thread block | One SM | All threads of a block run on the same SM |
| (formed automatically) | Warp | 32 consecutive threads of a block |
| Thread | One lane of a warp | Own registers; one slot in each arithmetic unit |

Two facts from NVIDIA's documentation anchor this:

- All threads of a thread block are executed by a single SM.
- There is no guarantee about the order in which thread blocks are scheduled, so a block cannot rely on results from other blocks.

## Why blocks exist

Why not just "a million threads"? Because the block is the unit that gets a home.

- **It fits on one SM.** That is what lets its threads share the SM's on-chip memory.
- **Its threads can synchronise.** They are in one place, so a barrier among them is cheap.
- **It is independent of other blocks.** The hardware may run blocks in any order, on any SM, any number at a time.

The third point is what makes programs portable. A GPU with 10 SMs runs a few blocks at a time and takes longer. A GPU with 150 SMs runs many at once. The program does not change.

## The life of a kernel launch

```mermaid
flowchart TD
    A[Host launches a kernel with a grid of blocks] --> B[Blocks wait in a queue on the GPU]
    B --> C{Does an SM have room<br/>for another block?}
    C -- yes --> D[Block is placed on that SM]
    C -- no --> B
    D --> E[Block is divided into warps of 32 threads]
    E --> F[Schedulers interleave the warps,<br/>hiding memory latency]
    F --> G{All threads of<br/>the block done?}
    G -- no --> F
    G -- yes --> H[Block's resources are freed]
    H --> C
    H --> I[All blocks done: the kernel is complete]
```

*Figure 12. How a grid drains through the SMs.*

An SM holds several blocks at once, as many as its registers, shared memory and slots allow (lecture 07). As each block finishes, another takes its place, until the grid is empty.

## Why the limits are what they are

| Rule in the programming model | Hardware reason |
| --- | --- |
| A block has a maximum number of threads | It must fit on one SM |
| Shared memory is per block | It is physically inside the SM running the block |
| Synchronisation barriers work within a block only | Other blocks may be on other SMs, or not yet started |
| Blocks must be independent | Their order and placement are not defined |
| Block sizes are usually multiples of 32 | To fill every warp |
| Kernels cannot directly read host memory | It is on the other side of PCI Express |

Each rule that seems arbitrary when learning GPU programming is the shadow of a hardware fact.

## Choosing sizes

The programmer picks the block size and the grid size. A reasonable starting point:

- **Block size:** a multiple of 32, commonly between 128 and 512. Large enough that an SM has several warps per block; small enough that several blocks fit on an SM.
- **Grid size:** however many blocks are needed to cover the data, rounding up.

There is no universally best block size. It depends on how many registers and how much shared memory the kernel uses, and on the GPU. Measure a few values.

## One element per thread

The simplest and most common design gives each thread one data element: one pixel, one array entry, one particle. The thread works out which element is its own from its indices, and consecutive threads take consecutive elements. That gives full warps (lecture 05), no divergence apart from the last warp (lecture 06), and coalesced access (lecture 09), all at once.

More elaborate designs exist, with each thread handling several elements or blocks cooperating in stages. They are refinements of this base case.

## What you control and what you do not

| You control | The hardware decides |
| --- | --- |
| The kernel code | Which SM runs which block |
| Block and grid dimensions | The order blocks run in |
| What goes in shared memory | How threads are grouped into warps |
| The data layout | Which warp runs each cycle |
| How many registers the code needs, indirectly | How many blocks fit on an SM |

Good GPU programming is arranging the left column so that whatever the right column does, the result is correct and fast.

## Exercises

1. A kernel is launched with 1,000 blocks of 256 threads on a GPU with 20 SMs, each of which can hold 4 such blocks. How many blocks run at once? How many warps is that?
2. Block A writes to an array and block B reads from it, expecting A's values. Why is this a bug even if it works on your machine?
3. Why can a barrier not synchronise threads in different blocks?
4. A block of 48 threads forms how many warps, with how many idle lanes? What would you change?
5. Trace Figure 12 for a grid of 6 blocks on a GPU with 2 SMs that hold 2 blocks each. In what order might the blocks run? Give two different valid orders.

## Check yourself

- Which hardware unit runs a thread block?
- Why must blocks be independent of each other?
- Give the hardware reason for one rule of the programming model.
