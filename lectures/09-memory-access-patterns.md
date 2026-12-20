# Lecture 09: Memory access patterns

**Goal:** understand why the order in which threads touch memory matters so much, and how data layout controls it.

![Coalesced and scattered access, and data layout](../diagrams/09-memory-access-patterns.svg)

*Figure 10. Top: the same eight reads arranged two ways. Bottom: two layouts for an array of 3D points.*

## A warp reads memory together

When a warp executes a load instruction, all its active lanes issue a read in the same cycle: up to 32 addresses at once. The memory system does not fetch single values. It fetches contiguous chunks.

What happens next depends on where the 32 addresses fall.

## Coalesced access

If lane `i` reads element `i` of an array, the 32 addresses are consecutive. They fall in one or two contiguous chunks. The hardware combines them into very few memory transactions. This is **coalescing**.

Every byte fetched is a byte some lane needs. Bandwidth is fully used.

## Scattered access

If the lanes read addresses far apart, each address falls in a different chunk. The hardware must issue many transactions for the same 32 values. Each transaction brings a whole chunk, of which only one value is wanted.

| | Coalesced | Scattered |
| --- | --- | --- |
| Transactions for 32 reads | 1 or 2 | Up to 32 |
| Fraction of fetched bytes actually used | Nearly all | A small fraction |
| Effective bandwidth | Full | A fraction of full |

For a memory-bound kernel (lecture 08), this difference translates directly into run time. Memory access pattern is very often the largest single factor in GPU performance.

## The rule

> Neighbouring threads should touch neighbouring memory.

In code, the simplest way to satisfy it is to index arrays directly by the thread's global index:

```c
int i = blockIdx.x * blockDim.x + threadIdx.x;
out[i] = f(in[i]);          // lane i touches element i: coalesced
```

## Patterns that break it

| Pattern | Example | Why it scatters |
| --- | --- | --- |
| Stride | `in[i * 8]` | Lanes land 8 elements apart |
| Indirection | `in[index[i]]` | Addresses depend on data |
| Column walk in row-major data | `m[i * width + c]` for a fixed `c` | Lanes are a whole row apart |
| Reversed or permuted order | `in[n - 1 - i]` is fine; a random permutation is not | Contiguity is what matters, not direction |
| Array of structs | `p[i].x` | Lanes are one struct apart, as below |

## Data layout: array of structs and struct of arrays

Consider a million particles, each with `x`, `y` and `z`.

**Array of structs (AoS)** stores them particle by particle:

```c
struct Particle { float x, y, z; };
Particle p[N];          // memory: x0 y0 z0 x1 y1 z1 x2 y2 z2 ...
```

A kernel that needs only `x` reads `p[i].x`. Consecutive lanes are 12 bytes apart. Two-thirds of every chunk fetched is `y` and `z` that nobody asked for.

**Struct of arrays (SoA)** stores each field in its own array:

```c
struct Particles { float *x, *y, *z; };   // memory: x0 x1 x2 ... y0 y1 y2 ... z0 z1 z2 ...
```

Now `x[i]` for consecutive lanes is consecutive memory. Every byte fetched is used.

| | Array of structs | Struct of arrays |
| --- | --- | --- |
| Natural in | Object-oriented code | Numerical code |
| Reading one field of every item | Wasteful | Ideal |
| Reading all fields of one item | Ideal | Several separate reads |
| Usual choice on a GPU | | Preferred |

CPU code often uses AoS because it is the natural way to model objects. Porting to a GPU frequently begins with converting the hot data to SoA.

## Two-dimensional data

For a row-major matrix, element `(row, col)` is at `row * width + col`. Moving along a row gives consecutive addresses. Moving down a column jumps by `width`.

So let the fastest-varying thread index run along the row. In a 2D kernel that means `x` maps to the column:

```c
int col = blockIdx.x * blockDim.x + threadIdx.x;   // lanes of a warp differ in col
int row = blockIdx.y * blockDim.y + threadIdx.y;
value = m[row * width + col];                       // consecutive lanes, consecutive addresses
```

Swapping the roles of `row` and `col` gives the right answer and scattered access.

## When scattering is unavoidable

Some problems are irregular by nature: graphs, sparse matrices, hash tables. Options:

1. **Reorder the data** so that items accessed together are stored together. Sorting by a spatial key is a common trick.
2. **Gather once.** Copy the scattered values into a dense array, then compute on that with coalesced access.
3. **Use shared memory.** Load a region with coalesced reads, then access it irregularly on-chip, where irregularity is cheap.
4. **Use a library** written for that structure.

## Writes follow the same rule

Stores coalesce the same way loads do. A kernel whose reads are orderly and whose writes are scattered has only solved half the problem.

## The link to earlier lectures

Three ideas from this course say the same thing in different ways:

- The warp is the unit of execution (lecture 05).
- Device memory has high bandwidth and high latency (lecture 08).
- So the unit of memory access is a warp's worth of addresses, and it is efficient only when they are close together.

## Exercises

1. Lanes read `a[i]`, `a[2*i]` and `a[i*i]`. Rank the three by how well they coalesce.
2. A struct has four `float` fields and a kernel uses one of them. With AoS, what fraction of the fetched bytes is useful? With SoA?
3. A kernel processes a matrix column by column, with consecutive threads in the same column. Is the access coalesced for row-major storage? How would you fix it without changing the storage?
4. Explain why `in[n - 1 - i]` still coalesces although the order is reversed.
5. A kernel does `out[perm[i]] = in[i]`, where `perm` is a random permutation. Which access is coalesced and which is not? Suggest a restructuring.
6. Convert this to SoA: `struct Pixel { unsigned char r, g, b, a; } image[N];`. When might the AoS form be acceptable here?

## Check yourself

- What does it mean for a warp's memory access to be coalesced?
- Why is struct of arrays usually preferred on a GPU?
- In a 2D kernel over row-major data, which thread index should map to the column, and why?
