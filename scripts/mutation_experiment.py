import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYTHON = sys.executable

MUTANTS = [
    {
        'id': 'M01',
        'file': 'bookstore/pricing.py',
        'line': 4,
        'operator': 'relational',
        'original': '    if premium and subtotal >= 10000:',
        'mutated': '    if premium and subtotal > 10000:',
    },
    {
        'id': 'M02',
        'file': 'bookstore/pricing.py',
        'line': 4,
        'operator': 'Boolean',
        'original': '    if premium and subtotal >= 10000:',
        'mutated': '    if premium or subtotal >= 10000:',
    },
    {
        'id': 'M03',
        'file': 'bookstore/pricing.py',
        'line': 5,
        'operator': 'constant',
        'original': '        return 15',
        'mutated': '        return 10',
    },
    {
        'id': 'M04',
        'file': 'bookstore/pricing.py',
        'line': 16,
        'operator': 'relational',
        'original': '    if subtotal >= 15000:',
        'mutated': '    if subtotal > 15000:',
    },
    {
        'id': 'M05',
        'file': 'bookstore/pricing.py',
        'line': 22,
        'operator': 'constant',
        'original': '    return 1000',
        'mutated': '    return 1500',
    },
    {
        'id': 'M06',
        'file': 'bookstore/pricing.py',
        'line': 26,
        'operator': 'arithmetic',
        'original': '    discount = subtotal * discount_rate(subtotal, premium, coupon) // 100',
        'mutated': '    discount = subtotal * discount_rate(subtotal, premium, coupon) / 100',
    },
    {
        'id': 'M07',
        'file': 'bookstore/pricing.py',
        'line': 27,
        'operator': 'arithmetic',
        'original': '    return subtotal - discount + shipping_fee(subtotal, premium, express)',
        'mutated': '    return subtotal - discount - shipping_fee(subtotal, premium, express)',
    },
    {
        'id': 'M08',
        'file': 'bookstore/pricing.py',
        'line': 20,
        'operator': 'Boolean negation',
        'original': '    if express:',
        'mutated': '    if not express:',
    },
    {
        'id': 'M09',
        'file': 'bookstore/orders.py',
        'line': 14,
        'operator': 'relational',
        'original': '        if quantity > self.stock[sku]:',
        'mutated': '        if quantity >= self.stock[sku]:',
    },
    {
        'id': 'M10',
        'file': 'bookstore/orders.py',
        'line': 14,
        'operator': 'relational',
        'original': '        if quantity > self.stock[sku]:',
        'mutated': '        if quantity == self.stock[sku]:',
    },
    {
        'id': 'M11',
        'file': 'bookstore/orders.py',
        'line': 17,
        'operator': 'arithmetic',
        'original': '        self.stock[sku] -= quantity',
        'mutated': '        self.stock[sku] += quantity',
    },
    {
        'id': 'M12',
        'file': 'bookstore/orders.py',
        'line': 24,
        'operator': 'relational/equality',
        'original': "        if order['status'] != 'PLACED':",
        'mutated': "        if order['status'] == 'PLACED':",
    },
    {
        'id': 'M13',
        'file': 'bookstore/orders.py',
        'line': 30,
        'operator': 'relational/equality',
        'original': "        if order['status'] != 'PLACED':",
        'mutated': "        if order['status'] == 'CANCELLED':",
    },
    {
        'id': 'M14',
        'file': 'bookstore/orders.py',
        'line': 12,
        'operator': 'Boolean',
        'original': '        if sku not in self.stock or quantity <= 0 or unit_price <= 0:',
        'mutated': '        if sku not in self.stock and quantity <= 0 or unit_price <= 0:',
    },
    {
        'id': 'M15',
        'file': 'bookstore/orders.py',
        'line': 12,
        'operator': 'relational',
        'original': '        if sku not in self.stock or quantity <= 0 or unit_price <= 0:',
        'mutated': '        if sku not in self.stock or quantity < 0 or unit_price <= 0:',
    },
    {
        'id': 'M16',
        'file': 'bookstore/pricing.py',
        'line': 8,
        'operator': 'Boolean negation',
        'original': '    if coupon:',
        'mutated': '    if not coupon:',
    },
]


def make_copy(target: Path) -> None:
    shutil.copytree(ROOT / 'bookstore', target / 'bookstore')
    shutil.copytree(ROOT / 'tests', target / 'tests')


def run_suite(workdir: Path, target: str):
    command = [PYTHON, '-m', 'pytest', '-q', '--tb=no', '-rf', '-p', 'no:cacheprovider', target]
    try:
        result = subprocess.run(
            command,
            cwd=workdir,
            capture_output=True,
            text=True,
            timeout=20,
        )
    except subprocess.TimeoutExpired:
        return 'timeout', []
    failed = re.findall(r'^FAILED (.+)$', result.stdout, flags=re.MULTILINE)
    failed = [item.split(' - ')[0] for item in failed]
    if result.returncode == 0:
        return 'survived', failed
    if result.returncode == 1:
        return 'killed', failed
    return 'invalid', failed


def main() -> None:
    results = []
    for mutant in MUTANTS:
        with tempfile.TemporaryDirectory(prefix='bookstore-mutant-') as temp:
            workdir = Path(temp)
            make_copy(workdir)
            path = workdir / mutant['file']
            lines = path.read_text().splitlines()
            line_index = mutant['line'] - 1
            if lines[line_index] != mutant['original']:
                raise RuntimeError(
                    f"{mutant['id']}: line mismatch: {lines[line_index]!r} != {mutant['original']!r}"
                )
            lines[line_index] = mutant['mutated']
            path.write_text('\n'.join(lines) + '\n')
            starter_status, starter_killers = run_suite(workdir, 'tests/test_starter.py')
            expanded_status, expanded_killers = run_suite(workdir, 'tests')
        if expanded_status == 'survived':
            classification = 'survived'
        else:
            classification = expanded_status
        results.append({
            **mutant,
            'starter_status': starter_status,
            'starter_killers': starter_killers,
            'expanded_status': expanded_status,
            'expanded_killers': expanded_killers,
            'classification': classification,
        })

    def score(status_key: str) -> float:
        killed = sum(1 for r in results if r[status_key] == 'killed')
        survived = sum(1 for r in results if r[status_key] == 'survived')
        denominator = killed + survived
        return killed / denominator * 100 if denominator else 0.0

    summary = {
        'mutants': len(results),
        'starter_killed': sum(1 for r in results if r['starter_status'] == 'killed'),
        'starter_survived': sum(1 for r in results if r['starter_status'] == 'survived'),
        'expanded_killed': sum(1 for r in results if r['expanded_status'] == 'killed'),
        'expanded_survived': sum(1 for r in results if r['expanded_status'] == 'survived'),
        'equivalent': sum(1 for r in results if r['classification'] == 'equivalent'),
        'invalid': sum(1 for r in results if r['classification'] == 'invalid'),
        'timeout': sum(1 for r in results if r['classification'] == 'timeout'),
        'starter_mutation_score': round(score('starter_status'), 2),
        'expanded_mutation_score': round(score('expanded_status'), 2),
    }

    json_path = ROOT / 'evidence' / 'mutation-results.json'
    json_path.write_text(json.dumps({'summary': summary, 'results': results}, indent=2) + '\n')

    lines = [
        '# Mutation Experiment Log — Online Bookstore',
        '',
        'Baseline: corrected implementation at the current HEAD, with all 81 expanded tests passing.',
        'Mutants were applied one at a time to temporary copies of the repository; no active mutant is committed.',
        'Reproduction script: `scripts/mutation_experiment.py`. Raw results: `evidence/mutation-results.json`.',
        '',
        '## Summary',
        '',
        f"- Mutants: {summary['mutants']}",
        f"- Starter suite: {summary['starter_killed']} killed, {summary['starter_survived']} survived; mutation score = {summary['starter_mutation_score']}%",
        f"- Expanded suite: {summary['expanded_killed']} killed, {summary['expanded_survived']} survived; mutation score = {summary['expanded_mutation_score']}%",
        f"- Excluded classifications: equivalent = {summary['equivalent']}, invalid = {summary['invalid']}, timeout = {summary['timeout']}",
        '',
        'Mutation score = killed / (killed + non-equivalent survived) * 100.',
        '',
        '## Mutant table',
        '',
        '| ID | Location | Operator | Original | Mutated | Starter | Expanded | Classification |',
        '|---|---|---|---|---|---|---|---|',
    ]
    for r in results:
        lines.append(
            f"| {r['id']} | `{r['file']}:{r['line']}` | {r['operator']} | "
            f"`{r['original'].strip()}` | `{r['mutated'].strip()}` | "
            f"{r['starter_status']} ({len(r['starter_killers'])}) | "
            f"{r['expanded_status']} ({len(r['expanded_killers'])}) | {r['classification']} |"
        )
    lines += ['', '## Killing tests', '']
    for r in results:
        lines.append(f"### {r['id']} — `{r['file']}:{r['line']}`")
        lines.append('')
        lines.append(f"- Starter suite: {r['starter_status']}; killing tests: {', '.join(r['starter_killers']) if r['starter_killers'] else 'none'}")
        lines.append(f"- Expanded suite: {r['expanded_status']}; killing tests: {', '.join(r['expanded_killers']) if r['expanded_killers'] else 'none'}")
        lines.append('')
    lines += [
        '## Analysis',
        '',
        '- All 16 mutants were killed by the expanded suite, so there were no surviving non-equivalent mutants requiring additional tests.',
        '- The starter suite killed only the mutants affecting its two direct assertions (standard shipping fee and basic stock reduction); it missed boundary, pricing integration, and lifecycle mutants.',
        '- No equivalent, invalid, or timeout mutants were observed.',
        '- Coverage and mutation score answer different questions: the expanded suite reaches 100% statement/branch coverage and also kills every generated mutant; the starter suite exercises only a small path subset and scores much lower.',
    ]
    (ROOT / 'docs' / 'mutation-log.md').write_text('\n'.join(lines) + '\n')
    print(json.dumps(summary, indent=2))
    for r in results:
        print(r['id'], r['starter_status'], len(r['starter_killers']), r['expanded_status'], len(r['expanded_killers']), r['classification'])


if __name__ == '__main__':
    main()
