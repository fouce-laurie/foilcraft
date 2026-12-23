function cfg=v14_slosh_config(P)
assert(P.cabin_retained.state_count==2,'当前演示仅支持X向；旧双向演示请重新选择半舱观察。');
s=P.cabin_retained.model_data;
validateattributes(s.modal_scale,{'numeric'},{'scalar','finite','>',0,'<=',.3});
validateattributes(s.damping_ratio,{'numeric'},{'scalar','finite','>=',0,'<=',1});
validateattributes(s.stop_fraction,{'numeric'},{'scalar','finite','>',.01,'<',.4});
validateattributes(s.wall_frequency_rad_s,{'numeric'},{'scalar','finite','>',0,'<=',40});
validateattributes(s.wall_damping_ratio,{'numeric'},{'scalar','finite','>=',0,'<=',1});
d=P.flood.geometry.dimensions_m(:);
cfg=[P.flood.capacity_m3;P.env.g;d;s.modal_scale;s.damping_ratio;s.stop_fraction;s.wall_frequency_rad_s;s.wall_damping_ratio;P.flood.volume_tolerance_m3;P.env.rho];
assert(numel(cfg)==12 && all(isfinite(cfg)));
end
