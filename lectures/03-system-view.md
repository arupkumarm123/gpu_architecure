# Lecture 03: The GPU in a system

**Goal:** see the GPU as one part of a computer, and identify the link that most often limits it.

![Host and device](../diagrams/03-system-view.svg)

*Figure 3. A discrete GPU is a second computer inside the first, with its own processor and its own memory.*

## Host and device

| Term | Means |
| --- | --- |
| **Host** | The CPU and the system memory attached to it |
| **Device** | The GPU and the memory attached to it |
| **Device memory** | Memory on the graphics card, often called VRAM |

A program always starts on the host. The host decides what the GPU should do, sends it data and commands, and collects results. The GPU never runs on its own initiative.

## Two memories

The CPU cannot read device memory directly, and the GPU's kernels cannot read ordinary host memory. Data needed on the other side must be copied across.

| | System memory | Device memory |
| --- | --- | --- |
| Typical size | Tens to hundreds of gigabytes | A few to tens of gigabytes; more on data-centre cards |
| Who uses it | Every program on the machine | The GPU only |
| Bandwidth to its processor | High | Very high |
| Expandable | Usually | No: soldered to the card |

The amount of device memory is a hard limit. If a problem does not fit, it does not run, and you must split it, shrink it, or use more GPUs.

## The link

The host and a discrete GPU talk over **PCI Express**. Compared with the memory on either side, it is narrow.

Rough orders of magnitude, which vary by generation and product:

| Path | Bandwidth |
| --- | --- |
| GPU to its own device memory | Hundreds of gigabytes per second |
| CPU to system memory | Tens of gigabytes per second |
| Host to device over PCI Express (16 lanes) | Roughly 16, 32 or 64 gigabytes per second for generations 3, 4 and 5 |

So moving a byte across the link costs far more than using it once it is there. This single fact drives a large share of GPU programming practice:

- Send data to the device once and keep it there.
- Do as much work as possible per transfer.
- Bring back only the results you need.

Lecture 11 covers transfers in detail.

## Who does what

```mermaid
sequenceDiagram
    participant App as Application (CPU)
    participant Drv as GPU driver (CPU)
    participant GPU as GPU
    App->>Drv: allocate device memory
    App->>Drv: copy input data
    Drv->>GPU: data over PCI Express
    App->>Drv: launch kernel
    Drv->>GPU: command
    Note over App: CPU is free to do other work
    Note over GPU: thousands of threads run
    App->>Drv: copy results back
    GPU->>Drv: data over PCI Express
    Drv->>App: results in host memory
```

*Figure 3b. The life of one GPU computation. The application never touches the hardware directly; the driver does.*

The **driver** is software from the GPU vendor that runs on the host. It turns API calls into commands the hardware understands, manages device memory, and schedules work from several programs onto one GPU.

Launching work is **asynchronous**: the host hands over a command and carries on. The two processors really do run at the same time.

## Discrete and integrated

| | Discrete GPU | Integrated GPU or system-on-chip |
| --- | --- | --- |
| Where | A separate card | On the same chip as the CPU |
| Memory | Its own | Shares system memory |
| Link to the CPU | PCI Express | On-chip |
| Copy cost | High | Low or none |
| Peak performance | Highest | Limited by power and shared memory bandwidth |
| Found in | Desktops, servers | Laptops, phones, embedded boards |

On a system-on-chip the CPU and GPU share one physical memory, so the copy problem largely disappears. The cost is that they also share its bandwidth and the chip's power budget.

## Many GPUs

Servers often hold several GPUs. Each has its own device memory. Data moving between GPUs normally passes over PCI Express, or over a faster vendor-specific GPU-to-GPU link where one is fitted. Splitting work across GPUs adds a new cost: communication between them.

## Power and cooling

A high-end GPU draws several hundred watts, more than most CPUs. Power delivery and cooling limit how many GPUs fit in a machine and how hard each can run. Performance per watt, not only peak performance, decides what data centres buy.

## Exercises

1. A data set is 24 GB. Your GPU has 16 GB of device memory. Describe two ways to process it.
2. At 32 GB/s, how long does it take to move 8 GB across the link? If the GPU then processes it in 50 ms, what fraction of the total time is transfer?
3. You run ten kernels in a row on the same data. Compare two designs: copy in and out around every kernel, or copy in once and out once. How many crossings does each make?
4. On a phone, the GPU shares memory with the CPU. Name one benefit and one cost.

## Check yourself

- What do "host" and "device" mean?
- Why is the PCI Express link called the bottleneck?
- What is the driver's job?
