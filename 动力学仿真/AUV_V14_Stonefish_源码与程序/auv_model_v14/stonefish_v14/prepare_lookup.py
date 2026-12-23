"""Convert MATLAB v7.3 containers for Octave; retain every numeric value."""
from pathlib import Path
import h5py
import numpy as np
from scipy.io import savemat
ROOT=Path(__file__).resolve().parent
source=ROOT.parent/'data/buoyancy_lookup.mat'
target=ROOT/'runtime/buoyancy_lookup_octave.mat'
if not target.exists() or target.stat().st_mtime<source.stat().st_mtime:
    def read(f,obj):
        if isinstance(obj,h5py.Group):
            return {k:read(f,v) for k,v in obj.items()}
        data=obj[()]
        if h5py.check_dtype(ref=obj.dtype):
            result=np.empty(data.T.shape,dtype=object)
            for index in np.ndindex(result.shape): result[index]=read(f,f[data.T[index]])
            return result
        if obj.attrs.get('MATLAB_class',b'')==b'char':
            return ''.join(chr(int(c)) for c in data.flatten())
        return data.T
    with h5py.File(source) as f: lookup=read(f,f['lookup'])
    temporary=target.with_suffix('.tmp.mat')
    savemat(temporary,{'lookup':lookup},do_compression=False,long_field_names=True)
    temporary.replace(target)
    print('Converted lookup without resampling:',target)
