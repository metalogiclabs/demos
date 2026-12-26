import json
from pathlib import Path
import subprocess

rows = json.load(open('records.json'))
data = ''.join(' '.join(map(str, r['sc']+r['sun']+r['earth']))+'\n' for r in rows)
for target, command in [('x86', []), ('arm', ['qemu-aarch64']), ('rv', ['qemu-riscv64'])]:
    for version in ['stock', 'fixed']:
        binary = './'+target+'-'+version
        result = subprocess.check_output(command+[binary], input=data, text=True)
        values = list(map(float, result.splitlines()))
        assert len(values) == len(rows)
        wrong = sum((v>0) != (r['oracle']>0) for r,v in zip(rows,values))
        rel = max(abs(v/r['oracle']-1) for r,v in zip(rows,values) if r['oracle']>0)
        print(binary,'wrong',wrong,'max relative error',rel)
        if version == 'fixed':
            assert wrong == 0 and rel < 0.02
            assert all(0<=v<=1 for v in values)
        for row,value in zip(rows,values):
            row[target+version] = value
Path('tested.json').write_text(json.dumps(rows))

def flag(x):
    return str(x>0).lower()

source = Path('eclipse/Crescent.lean').read_text()
source += '\nset_option maxRecDepth 10000\nset_option maxHeartbeats 8000000\n'
source += 'def samples : List Sample := [\n'
source += ',\n'.join('⟨%d,%d,%s,%s⟩' % (r['lhs'],r['rhs'],flag(r['light']),flag(r['x86fixed'])) for r in rows)
source += ']\n'
source += 'theorem qualified : samples.all (fun s => s.fixed == visible s) = true := by decide\n'
source += 'theorem least (g : Sample → Bool) (h : ∀ s ∈ samples, g s = visible s) : changes Sample.fixed samples ≤ changes g samples := minimal samples qualified g h\n'
n = sum((r['light']>0)!=(r['oracle']>0) for r in rows)
source += f'theorem count : changes Sample.fixed samples = {n} := by decide\n'
source += '#print axioms qualified\n#print axioms least\n#print axioms count\n'
Path('Certificate.lean').write_text(source)
print('minimum native decision edits',n)
