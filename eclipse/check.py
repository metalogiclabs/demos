import ast
import math
import json
from pathlib import Path
import subprocess

rows = json.load(open('records.json'))
data = ''.join(' '.join(map(str, r['sc']+r['sun']+r['earth']+[6378136.6]))+'\n' for r in rows)
test = Path('b/src/simulation/environment/eclipse/_UnitTest/test_eclipse.py')
tree = ast.parse(test.read_text())
cases = next(ast.literal_eval(n.args[1]) for n in ast.walk(tree) if isinstance(n,ast.Call)
             and len(n.args)>1 and getattr(n.args[0],'value',None)=='planet_position, expected')
controls = []
for position, expected in cases:
    for direction in [-math.inf, None, math.inf]:
        p = [math.nextafter(x,direction) if direction else x for x in position]
        data += '0 0 0 151087489356.38785 0 0 '+' '.join(map(str,p))+' 1000000\\n'
        controls.append(expected)
assert len(controls)==27
for target, command in [('x86', []), ('arm', ['qemu-aarch64']), ('rv', ['qemu-riscv64'])]:
    for version in ['stock', 'fixed']:
        binary = './'+target+'-'+version
        result = subprocess.check_output(command+[binary], input=data, text=True)
        values = list(map(float, result.splitlines()))
        assert len(values) == len(rows)+len(controls)
        residual = max(abs(a-b) for a,b in zip(values[len(rows):],controls))
        print(binary,'27 upstream controls, max absolute error',residual)
        assert residual <= 5e-13
        values = values[:len(rows)]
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
