"""Build adapters, retaining the Octave reference for unsupported inputs."""
from pathlib import Path
import subprocess
ROOT=Path(__file__).resolve().parent
for name,folder in [('isequaln','general'),('validateattributes','miscellaneous'),('cross','linear-algebra')]:
    source=ROOT/'runtime/octave/usr/share/octave/6.4.0/m'/folder/(name+'.m')
    reference=source.read_text().replace(name,'v14_reference_'+name).split('\n%!')[0]
    (ROOT/'compat'/('v14_reference_'+name+'.m')).write_text(reference)
    cpp='equaln_mex.cpp' if name=='isequaln' else name+'_mex.cpp'
    command=['g++','-std=c++17','-O2','-fno-fast-math','-ffp-contract=off','-fPIC','-shared','-I'+str(ROOT/'runtime/octave/usr/include/octave-6.4.0/octave'),str(ROOT/'cpp'/cpp),'-o',str(ROOT/'compat'/(name+'.new.mex'))]
    subprocess.run(command,check=True)
    (ROOT/'compat'/(name+'.new.mex')).replace(ROOT/'compat'/(name+'.mex'))
