"""Measured instantaneous paired-pod position, without cumulative offsets."""
import numpy as np


def update_mount(parameters, lowered):
    cfg=parameters.setdefault('native_v14',{})
    base=cfg.setdefault('prop_pair_original_offset_b',
                        list(parameters['geom']['prop']['offset_rear_tip_b']))
    parameters['geom']['prop']['offset_rear_tip_b']=(
        np.asarray(base,float)+[0.,0.,.18 if lowered else 0.]).tolist()
    cfg['prop_pair_lowered']=bool(lowered)
