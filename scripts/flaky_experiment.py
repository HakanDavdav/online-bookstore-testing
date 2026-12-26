import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYTHON = sys.executable

BEFORE = '''state = []


def test_a_reserve():
    state.append('reservation')


def test_b_expects_clean_state():
    assert state == []
'''

AFTER = '''import pytest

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
'''


def run_once(test_file: Path, target: str):
    result = subprocess.run(
        [PYTHON, '-m', 'pytest', '-q', '--tb=no', '-p', 'no:cacheprovider', target],
        cwd=test_file.parent,
        capture_output=True,
        text=True,
        timeout=20,
    )
    return result.returncode, result.stdout.strip().splitlines()[-1] if result.stdout.strip() else ''


def main() -> None:
    lines_before = []
    lines_after = []
    with tempfile.TemporaryDirectory(prefix='bookstore-flaky-') as temp:
        temp_path = Path(temp)
        test_file = temp_path / 'test_order_dependent.py'
        test_file.write_text(BEFORE)
        code, summary = run_once(test_file, 'test_order_dependent.py::test_b_expects_clean_state')
        lines_before.append(f'single test_b (before): returncode={code}; {summary}')
        for i in range(1, 11):
            code, summary = run_once(test_file, 'test_order_dependent.py')
            lines_before.append(f'full run {i} (before): returncode={code}; {summary}')
        test_file.write_text(AFTER)
        for i in range(1, 11):
            code, summary = run_once(test_file, 'test_order_dependent.py')
            lines_after.append(f'full run {i} (after): returncode={code}; {summary}')
    (ROOT / 'evidence' / 'flaky-before.txt').write_text('\n'.join(lines_before) + '\n')
    (ROOT / 'evidence' / 'flaky-after.txt').write_text('\n'.join(lines_after) + '\n')
    print('\n'.join(lines_before))
    print('---')
    print('\n'.join(lines_after))


if __name__ == '__main__':
    main()
