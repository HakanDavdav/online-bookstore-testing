# Flaky / Order-Dependent Test Investigation — Online Bookstore

This experiment is separate from the production test suite. No unstable test was added to `tests/`; the demonstration is generated in a temporary directory by `scripts/flaky_experiment.py`.

## Demonstration

Unrepaired test file:

```python
state = []


def test_a_reserve():
    state.append('reservation')


def test_b_expects_clean_state():
    assert state == []
```

Cause: `state` is shared mutable module-level state. Running the file in declaration order lets `test_a_reserve` pollute the input of `test_b_expects_clean_state`. The failure depends on test order rather than a product defect; running `test_b_expects_clean_state` alone passes.

## Repair

The repaired test file clears shared state before and after every test through an autouse fixture, giving each test an isolated fixture state:

```python
import pytest

state = []


@pytest.fixture(autouse=True)
def clean_state():
    state.clear()
    yield
    state.clear()


def test_a_reserve():
    state.append('reservation')


def test_b_expects_clean_state():
    assert state == []
```

## Results

| Phase | Execution | Outcome |
|---|---|---|
| Before repair | `test_b_expects_clean_state` alone | 1 passed |
| Before repair | Full file, repeats 1-10 | 1 failed, 1 passed on all 10 runs |
| After repair | Full file, repeats 1-10 | 2 passed on all 10 runs |

Evidence files: `evidence/flaky-before.txt`, `evidence/flaky-after.txt`.

## Conclusion

The instability was order dependence caused by shared mutable state. Isolating state with a fixture made the result deterministic. The final `tests/` directory contains no intentionally unstable test.
