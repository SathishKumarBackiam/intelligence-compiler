# intelligence-compiler
Compile repeated agent workflows into reusable local routines and measure when changing assumptions require a return to model reasoning.

**One successful example fits eight different programs.** When an agent turns `iris/iris` into the tenant name `iris`, did it select the first field or the second? Did it normalize case or strip whitespace? A cached example cannot tell you.

This project isolates a small operation from a larger agent workflow. It synthesizes routines from input/output traces, executes them locally and returns a reason for deferring uncertain requests to a planner.

## Try it

Python 3.10+ and the standard library are enough. No provider is contacted.

```bash
python experiment.py --case 1
python experiment.py --check
python -m unittest -v
```

```python
from compiler import synthesize
r = synthesize([("iris/iris", "iris")], "v1")
print(r.suggest("ash/ash", "v1"))  # ('ash', 'local')
print(r.suggest("ash/elm", "v1"))  # (None, 'candidate disagreement')
print(r.suggest("ash/ash", "v2"))  # (None, 'contract changed')
```

The second trace, `" NOVA /east" → "nova"`, identifies one routine within the chosen language. For the original contract it selects the first field, removes surrounding whitespace and lowercases it. Changing the declared contract invalidates the routine even if the new input happens to look familiar.

## What was measured

Two training sets × two contract versions × twelve held-out inputs = 48 cases. Each case gets the same hand-written reference answer. A null local output means the planner would be asked to handle it. Actual cost, tokens, model accuracy and latency are unmeasured.

| Policy | Local decisions | Deferred | Incorrect local decisions |
|---|---:|---:|---:|
| Always plan | 0 | 48 | 0 |
| First fitting routine, if two fields | 44 | 4 | 18 |
| First fit with shape and version checks | 20 | 28 | 7 |
| Require a unique routine plus checks | 10 | 38 | 0 |
| Require all fitting routines to agree on the input plus checks | 12 | 36 | 0 |

**The tradeoff:** agreement on one input permitted two more local answers than requiring a single surviving program. Both strategies avoided errors in this fixture. The first-fit baselines depend on enumeration order. Their error counts are not universal properties of synthesis.

## Inspect and extend

- [compiler.py](compiler.py) defines twelve transformations from two positions, two whitespace choices and three case operations. It does not execute arbitrary generated code.
- [experiment.py](experiment.py) defines labeled traces, contract changes and the reference planner.
- [results.json](results.json) records all candidate counts, local outputs and fallback reasons.

The exercise assumes the intended operation remains in the candidate language and that contract changes are announced. If the service silently swaps field order, even a unique routine can act on the wrong tenant. A test demonstrates that blind spot. This example produces strings only and never calls a tenant service.

For broader agent workflow compilation, see [TraceCompiler](https://arxiv.org/abs/2608.02680) and [FlashScript](https://arxiv.org/abs/2610.33876). Here the research question is when to abstain given several equally consistent routines.

Sathish Kumar Backiam · [xpath.io](https://xpath.io) · Built with AI assistance using synthetic data.
