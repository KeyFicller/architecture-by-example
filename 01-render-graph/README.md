# Render Graph · How many buffers does a frame need?

The renderer produces a sunset with bloom and an optional outline for debugging. The baseline, [eager()](main.cpp), runs all six passes and keeps every image.

## Run

From this directory, run the CPU renderer with no external assets or graphics driver.

```sh
c++ -std=c++20 -O2 main.cpp -o /tmp/render-graph-example
/tmp/render-graph-example | python3 -m json.tool
```

In the [interactive lab](https://keyficller.github.io/architecture-by-example/labs.html?lang=en#render-graph), select Combine to inspect its inputs. Change the target from Film to Edges and compare the remaining passes.

## Schedule before allocating

Each pass writes one image and reads only declared inputs. Arrows point from producer to consumer.

```text
Scene ──┬────────────────────────┐
        ├── Bright ── Blur ──────┴── Combine ── Film
        └── Edges
```

[compile()](graph.hpp) constructs a plan in three steps.

1. Visit dependencies from the target. Schedule producers before consumers. Skip completed passes and reject cycles on the recursion stack.
2. Record the last read of each image. Combine still needs Scene after Bright has read it.
3. Assign physical buffers. A buffer is available only when its previous image’s last read is **strictly earlier** than the next write. A pass needs its inputs and output at the same time.

For Film, each column represents one pass. Repeated names show how long an image must remain live.

| Buffer | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| S0 | Scene | Scene | Scene | Scene | Film |
| S1 | | Bright | Bright | Combine | Combine |
| S2 | | | Blur | Blur | |

Pass 3 retains Scene, reads Bright and writes Blur. With this order and no in-place writes, three buffers are necessary.

## Results

Each entry gives the number of passes and buffers.

| Target | Eager | Cull | Cull + reuse |
| --- | --- | --- | --- |
| Film | 6 / 6 | 5 / 5 | 5 / 3 |
| Edges | 6 / 6 | 2 / 2 | 2 / 2 |
| Blur | 6 / 6 | 3 / 3 | 3 / 2 |

A buffer occupies 480 × 270 × 3 = 388,800 bytes. The counts exclude verification copies and process overhead. Compiling the graph recalculates lifetimes when the target or dependencies change.

The two paths share [pixel operations](pixels.hpp). The verifier checks each pass against the baseline before its buffer can be reused, for all six targets and both compiled plans. Shared rendering bugs can escape this comparison.

## Test the lifetime rule

In a copy, change `busyThrough[s] >= t` to `busyThrough[s] > t` and rerun. This allows a pass to overwrite an image it still reads. A neighborhood blur needs adjacent pixels that may already have been replaced.

The model assumes serial execution, identical image formats and sizes, and no external side effects. See [Unreal Engine’s Render Dependency Graph](https://dev.epicgames.com/documentation/unreal-engine/render-dependency-graph-in-unreal-engine) for transient resources and GPU synchronization.
