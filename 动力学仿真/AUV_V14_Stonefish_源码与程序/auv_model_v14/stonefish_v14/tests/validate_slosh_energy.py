from pathlib import Path
import hashlib,json,subprocess
ROOT=Path(__file__).resolve().parents[1];binary=ROOT/'build/slosh_demo/energy_test'
subprocess.run(['g++','-std=c++17','-O3','-fno-fast-math','-ffp-contract=off','-I'+str(ROOT/'cpp'),str(ROOT/'tests/slosh_energy_test.cpp'),'-o',str(binary)],check=True)
report=json.loads(subprocess.check_output([str(binary)],text=True));assert report['passed']
report['source_sha256']={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in ['cpp/slosh_demo.hpp','tests/slosh_energy_test.cpp']}
(ROOT/'results/slosh_energy_validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
