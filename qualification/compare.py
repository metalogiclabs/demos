"""Compare actual guest callbacks, independently of target labels in replay.py."""
from pathlib import Path

results = {}
for path in Path('runs').glob('*/serial.log'):
    lines = path.read_text().splitlines()
    assert lines.count('ROS_PASS') == 1 and 'PROBE_FAILED' not in lines
    traces = [line.split() for line in lines if line.startswith('TRACE ')]
    assert len(traces) == 3
    result = {key: bits for _,key,bits in traces}
    assert all(len(bits)==116 and set(bits)=={'0','1'} for bits in result.values())
    assert all(a!=b for a,b in zip(result['off'],result['explicit']))
    results[path.parent.name] = result
assert len(results)==3
for mode in ['off','explicit','fast']:
    distinct = len({row[mode] for row in results.values()})
    print(mode, distinct, 'distinct decision traces')
    assert distinct == (2 if mode=='fast' else 1)
for target, row in sorted(results.items()):
    expected = 'off' if target.endswith('x86-64') else 'explicit'
    assert row['fast'] == row[expected]
    print(target, 'matches', expected)
