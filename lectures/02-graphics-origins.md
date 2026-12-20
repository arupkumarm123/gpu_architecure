# Lecture 02: The graphics pipeline that shaped the GPU

**Goal:** see why hardware built to draw triangles turned into a general parallel computer.

![The graphics pipeline](../diagrams/02-graphics-pipeline.svg)

*Figure 2. A simplified real-time rendering pipeline. Blue stages run a small user-supplied program once per element.*

## The problem graphics hardware solves

A game shows a 3D scene as a 2D image, and does it again 60 or more times per second. A scene is made of triangles. Each frame, the hardware must work out where every triangle lands on the screen and what colour every pixel should be.

A full-HD image has about two million pixels. At 60 frames per second that is over a hundred million pixel colours per second, before counting pixels drawn more than once.

## The stages

| Stage | Input | Output | Work |
| --- | --- | --- | --- |
| Vertex shader | One vertex | Its position on screen | Matrix arithmetic per vertex |
| Primitive assembly | Vertices | Triangles | Group vertices by three |
| Rasteriser | A triangle | The pixels it covers | Find covered pixels |
| Fragment shader | One covered pixel | A colour | Lighting and texturing per pixel |
| Output merger | Colours and depths | The final image | Keep the nearest surface; blend |

A **fragment** is a candidate pixel: one triangle's contribution at one screen position. Several triangles may cover the same position, and the output merger keeps the nearest.

## The two properties that matter

Look at the vertex and fragment shaders:

1. **Every element runs the same program.** All vertices of an object go through one vertex shader. All its pixels go through one fragment shader.
2. **Elements are independent.** The colour of one pixel does not depend on the computed colour of its neighbour.

Same program, independent data, enormous count. That is exactly the workload from lecture 01, and hardware built for it is hardware built for data parallelism in general.

## Three steps to a general-purpose processor

**Fixed function.** Early graphics chips hard-wired each stage. You could set parameters, such as light positions, but not change the calculation.

**Programmable shaders.** From the early 2000s, the vertex and fragment stages became programmable. Developers wrote small programs, called shaders, and the hardware ran them per vertex and per pixel. At first there were separate processors for the two stages.

**Unified processors.** Separate vertex and pixel processors wasted capacity: a scene heavy in geometry left pixel hardware idle, and the reverse. In the mid-2000s the two were merged into one pool of identical programmable processors that could run either kind of shader.

That pool is a general parallel machine. Researchers had already been disguising scientific calculations as pixel shading to use it. In November 2006 NVIDIA introduced CUDA, which let programmers use the same processors directly, without pretending to draw anything.

## What graphics left behind in the architecture

Many features of today's GPUs make sense once you know their origin:

| Feature | Graphics origin |
| --- | --- |
| Thousands of simple cores | Millions of pixels, each a small job |
| One instruction stream for many threads | Every pixel runs the same shader |
| Strong single-precision floating point | Colours and coordinates are floats |
| Very high memory bandwidth | Textures and frame buffers are large and read constantly |
| Texture units with built-in filtering | Sampling images at fractional positions |
| Weak handling of divergent branches | Shaders were short and mostly branch-free |
| Throughput over latency | Only the finished frame matters, not any one pixel |

## Where graphics and compute meet today

Modern GPUs do both jobs with the same cores. A game's frame and a neural network's layer are scheduled onto the same streaming multiprocessors (lecture 04). The fixed-function parts, the rasteriser and the output merger, sit alongside and are simply unused by compute workloads.

Graphics has also borrowed back from compute. "Compute shaders" let a game run general parallel code inside its rendering, for physics or post-processing.

## A note on mobile GPUs

Phones and tablets often use **tile-based rendering**. The screen is divided into small tiles, and each tile is rendered completely, in fast on-chip memory, before moving to the next. This cuts traffic to main memory, which saves power. The principle is the same as in lecture 08: keep work in small, fast memory.

## Exercises

1. A 4K display has 3840 × 2160 pixels. At 120 frames per second, how many pixel colours are produced per second, at minimum?
2. Before unified processors, a card might have 8 vertex and 24 pixel processors. Describe a scene that wastes the pixel processors, and one that wastes the vertex processors.
3. Pick three rows of the "left behind" table and explain how each helps or hinders a non-graphics workload such as matrix multiplication.
4. Why is the rasteriser a fixed-function stage while the fragment shader is programmable? Think about how often each needs to change between applications.

## Check yourself

- Which two properties of shading make it a parallel workload?
- What problem did merging vertex and pixel processors solve?
- Name one architectural feature of GPUs that is a direct consequence of graphics.
