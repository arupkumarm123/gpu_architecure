# Lecture 11: Moving data

**Goal:** understand the path data takes between host and device, and the techniques that make it cheaper.

![Pageable and pinned transfers](../diagrams/11-data-path.svg)

*Figure 13. Two paths from host memory to device memory.*

## The cost model

From lecture 03: the link between host and device is much narrower than the memory on either side. Every transfer has two costs.

| Cost | Depends on |
| --- | --- |
| A fixed overhead per transfer | The number of transfers |
| Time proportional to the size | The bytes moved, divided by the link's bandwidth |

So many small transfers are worse than one large one, and moving data you do not need is pure loss.

## Pageable and pinned memory

Ordinary host memory is **pageable**. The operating system may move its pages around in physical memory, or write them out to disk, at any time.

A device cannot safely read from memory that might move in the middle of the transfer. So when you copy from a pageable buffer, the driver first copies the data into a buffer of its own that is fixed in place, and transfers from there. That is two copies.

**Pinned** memory, also called page-locked memory, is host memory the operating system has promised not to move. The device can transfer from it directly. That is one copy.

| | Pageable | Pinned |
| --- | --- | --- |
| Copies per transfer | Two | One |
| Transfer speed | Lower | Higher |
| Asynchronous transfer | Limited | Yes |
| Cost to allocate | Low | Higher |
| Effect on the rest of the system | None | Reduces memory the OS can manage freely |

Pinned memory is a scarce resource. Pin the buffers that are transferred repeatedly. Do not pin everything: memory the operating system cannot move or swap is memory taken from every other program.

## Asynchronous transfers and overlap

A plain transfer makes the host wait until it is done. With pinned memory, a transfer can be started and left to run while the host, and the GPU, do other things.

That makes it possible to overlap stages. Process a large data set in chunks:

| Time step | Transfer in | Compute | Transfer out |
| --- | --- | --- | --- |
| 1 | chunk 1 | | |
| 2 | chunk 2 | chunk 1 | |
| 3 | chunk 3 | chunk 2 | chunk 1 |
| 4 | chunk 4 | chunk 3 | chunk 2 |

After the first two steps, input, computation and output all proceed at once. The total time approaches the time of the slowest stage, not the sum of all three. In CUDA, independent sequences of operations like these are called streams.

## Unified memory

**Unified memory** gives a single address that is valid on both host and device. The system moves pages to wherever they are accessed, on demand.

| | Explicit copies | Unified memory |
| --- | --- | --- |
| Programming effort | You write every transfer | None |
| Control | Complete | The system decides |
| Cost visibility | Obvious | Hidden: appears as slow first access |
| Risk | Forgetting a copy | Data bouncing back and forth unnoticed |

Unified memory makes programs much simpler, especially with complex data structures. Its danger is "ping-pong": if the host and device take turns touching the same pages, they migrate back and forth, and each migration costs a transfer.

Unified memory does not remove the link. It hides the bookkeeping.

## Systems where the copy really disappears

On a system-on-chip, such as those in phones, some laptops and embedded boards, the CPU and GPU share one physical memory. A buffer can be made visible to both without copying any bytes. The trade-offs are those of lecture 03: shared bandwidth and a shared power budget.

## Several GPUs

With more than one GPU, data may also move between devices.

| Path | Notes |
| --- | --- |
| GPU to host to GPU | Two crossings of the link; slowest |
| GPU to GPU over PCI Express | One crossing, peer to peer |
| GPU to GPU over a dedicated vendor link | Fastest, where fitted |

Splitting a problem across GPUs works well when the pieces need to exchange little data, and poorly when every step needs data from everywhere.

## Reducing the data itself

The cheapest transfer is the one that does not happen, and the next cheapest moves fewer bytes.

1. **Keep data on the device** between kernels.
2. **Generate data on the device** when it can be computed: do not transfer a grid of coordinates you could calculate from indices.
3. **Reduce on the device.** If you need a sum or a maximum, compute it there and bring back one number, not the array.
4. **Use smaller types** where precision allows.
5. **Transfer only what changed.**
6. **Batch** many small items into one transfer.

## A worked estimate

A program sends 4 GB to the GPU, runs a kernel for 100 ms, and brings 4 GB back, over a link that sustains 20 GB/s.

| Stage | Time |
| --- | --- |
| Transfer in | 4 / 20 = 200 ms |
| Kernel | 100 ms |
| Transfer out | 200 ms |
| **Total** | **500 ms** |

Transfers are 80% of the time. Making the kernel twice as fast saves 50 ms, a 10% improvement. Halving the data transferred saves 200 ms. Always work out where the time goes before optimising.

## Exercises

1. Repeat the worked estimate with 10 kernels run in sequence on the same data, with one transfer in and one out. What fraction is transfer now?
2. Why can the device not read directly from pageable memory?
3. A program pins 90% of system memory to speed up transfers. What might go wrong?
4. With unified memory, a loop alternates: the host updates an array, the device processes it, 1,000 times. Describe what happens to the pages and suggest a better structure.
5. In the overlap table, each stage takes 1 time unit per chunk. How long do 100 chunks take with overlap, and without?
6. A kernel computes the average brightness of an image. Compare bringing back the whole image and averaging on the host with averaging on the device.

## Check yourself

- Why does a transfer from pageable memory need two copies?
- What is the main risk of unified memory?
- Name three ways to reduce the amount of data crossing the link.
