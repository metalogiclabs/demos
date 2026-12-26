import json
import subprocess
from pathlib import Path

rows = json.loads(Path('reference/records.json').read_text())
assert len(rows) == 180
inputs = ''.join(' '.join(map(str, r['sc']+r['sun']+r['earth']))+'\n' for r in rows)
for target, cmd in [('x86', []), ('arm', ['qemu-aarch64']), ('rv', ['qemu-riscv64'])]:
    for version in ['stock', 'fixed']:
        name = target+'-'+version
        result = subprocess.check_output(cmd+['./'+name], input=inputs, text=True)
        values = list(map(float, result.splitlines()))
        assert len(values) == len(rows) and all(0 <= v <= 1 for v in values)
        misses = sum((r['oracle']>0)!=(v>0) for r,v in zip(rows,values))
        peak = max(abs(v/r['oracle']-1) for r,v in zip(rows,values) if r['oracle']>0)
        print(name, 'misses', misses, 'peak relative error', peak, flush=True)
        if version == 'fixed':
            assert misses == 0 and peak < 0.01
        else:
            assert misses > 0
        for r,v in zip(rows,values):
            r[name] = v
Path('results.json').write_text(json.dumps(rows))
