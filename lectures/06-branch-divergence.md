# Lecture 06: Branch divergence

**Goal:** understand what happens when threads in one warp disagree about which way to go, and what it costs.

![Branch divergence in one warp](../diagrams/06-branch-divergence.svg)

*Figure 6. Eight lanes of a warp at an if-else. Four threads take each side. Each column is one step in time.*

## The problem

A warp executes one instruction at a time on all its lanes (lecture 05). Now the threads reach:

```c
if (x > 0) {
    y = a * x;      // then-branch
    y = y + b;
} else {
    y = -x;         // else-branch
    y = y * c;
}
```

Some threads have `x > 0` and some do not. They need different instructions next. The warp can issue only one.

## What the hardware does

It runs both sides, one after the other:

1. Evaluate the condition on all lanes. Record which lanes are true: this is the **active mask**.
2. Run the then-branch. Lanes where the condition was false are **masked off**: the instruction is issued, but their results are discarded and their state does not change.
3. Flip the mask. Run the else-branch with the other lanes masked off.
4. **Reconverge.** After the if-else, all lanes are active again.

NVIDIA's documentation describes it this way: threads that do not follow a branch are masked off while the threads that do follow it are executed.

## The cost

Count the steps in Figure 6. The warp spends 4 steps on the branch bodies. A thread that took the then-branch needed only 2 of them. In every one of those 4 steps, half the lanes did nothing.

| Situation | Steps for the if-else body | Lanes doing useful work |
| --- | --- | --- |
| All threads take the then-branch | 2 | 8 of 8 |
| All threads take the else-branch | 2 | 8 of 8 |
| Threads split between the two | 4 | 4 of 8 in each step |

The time for a diverged warp is the **sum** of both paths, not the longer of the two. Correctness is unaffected. Only throughput suffers.

## Divergence is per warp

The mask belongs to a warp. Two important consequences:

- **If all 32 threads of a warp agree, there is no penalty**, whichever way they go. A branch is not expensive in itself. Disagreement within a warp is.
- **Different warps can go different ways for free.** Warp 0 can take the then-branch while warp 1 takes the else-branch; each runs only the path it needs.

So the question is never "does this code have branches?" It is "will threads in the same warp take different paths?"

## Patterns, from harmless to costly

| Pattern | Divergence | Why |
| --- | --- | --- |
| `if (i < n)` bounds check | Almost none | Only the last warp can be split |
| A condition that is the same for a whole block | None | All lanes agree |
| A condition on sorted or grouped data | Little | Neighbouring threads usually agree |
| A condition on random data | Heavy | Each lane decides independently |
| A loop whose trip count depends on the data | Heavy | The warp runs until its slowest lane finishes |
| Deeply nested data-dependent branches | Severe | The mask splits again at each level |

The data-dependent loop deserves attention. If one lane needs 1,000 iterations and the other 31 need 10, the whole warp is occupied for 1,000 iterations, with 31 lanes masked off for most of them.

## Reducing divergence

1. **Arrange the data so neighbours agree.** Sorting or grouping items by the branch they will take puts like with like in each warp.
2. **Replace a branch with arithmetic.** `y = max(x, 0)` or a conditional select computes both values and picks one, with no divergent control flow. For short branch bodies this is usually faster. Compilers often do it automatically.
3. **Move the decision out of the inner loop.** Decide once per thread, not once per iteration.
4. **Split the work.** Run one kernel over the items of the first kind and another over the rest.
5. **Accept it.** A little divergence in a small part of the run time does not matter. Measure before restructuring anything.

## The contrast with a CPU

A CPU handles a branch by predicting it. A wrong guess costs a few wasted cycles on one core. A GPU does not predict; it masks. A split costs lane-time across the whole warp. This is one reason branch-heavy, irregular code belongs on the CPU (lecture 01).

## An example of when it does not matter

The standard bounds check:

```c
int i = blockIdx.x * blockDim.x + threadIdx.x;
if (i < n) { out[i] = f(in[i]); }
```

In all warps but possibly the last one, every thread has `i < n`. Those warps do not diverge at all. Only the final warp of the final block may have some lanes inside and some outside. The cost is negligible.

## Exercises

1. An if-else has a 10-instruction then-branch and a 30-instruction else-branch. How many instruction steps does a warp spend on it when: all threads go one way; all go the other; they split?
2. The condition is `(threadIdx.x % 2 == 0)`. How does each warp behave? Now the condition is `(threadIdx.x < 128)` in a block of 256. How does each warp behave?
3. A per-thread loop runs between 1 and 100 iterations depending on the data, averaging 10. Roughly how long is a warp busy if the counts are random? What changes if the data is sorted by iteration count?
4. Rewrite `if (x < 0) y = 0; else y = x;` with no branch.
5. Why does a branch on a value that is constant for the whole kernel launch cost nothing?

## Check yourself

- What is an active mask?
- Why is the cost of a diverged if-else the sum of both sides?
- When is a branch free on a GPU?
