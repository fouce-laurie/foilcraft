"""Vector corner interpolation must match the previous independent SciPy channels."""
import numpy as np
from scipy.interpolate import RegularGridInterpolator
from auv14.buoyancy import _linear_value


def test_shared_corner_interpolation_preserves_channels_and_boundaries():
    rng=np.random.default_rng(2411)
    axes=tuple(np.sort(rng.uniform(-2,2,n)) for n in (7,8,9))
    values=rng.normal(size=(7,8,9,4))
    original=[RegularGridInterpolator(axes,values[...,i]) for i in range(4)]
    points=[np.array([a[k] for a in axes]) for k in (0,-1)]
    points+=list(rng.uniform([a[0] for a in axes],[a[-1] for a in axes],size=(300,3)))
    for point in points:
        np.testing.assert_allclose(_linear_value(axes,values,point),
            [f([point])[0] for f in original],rtol=2e-14,atol=2e-14)
    assert np.isnan(_linear_value(axes,values,[99,0,0])).all()
