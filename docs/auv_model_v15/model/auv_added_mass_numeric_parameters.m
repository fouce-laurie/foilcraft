function K=auv_added_mass_numeric_parameters(P)
% Fixed numeric ABI shared by the exact added-mass accelerator and builder.
A=P.added_mass;
K.added_mass=struct('strip_count',A.strip_count,'surface_smoothing',A.surface_smoothing,...
 'residual_fraction',A.residual_fraction,'hull_diagonal',A.hull_diagonal,...
 'pod_diagonal',A.pod_diagonal,'fixed_pod_diagonal',A.fixed_pod_diagonal,...
 'fin_thickness',A.fin_thickness,'component_scale',A.component_scale);
% V14附加质量始终按自身实际浸没计算，与受力分支surface开关独立。
K.surface=struct('enable',true,'waterline_depth',P.buoy.waterline_depth);
K.env=struct('rho',P.env.rho);
K.geom.hull=struct('center_b',P.geom.hull.center_b,'L',P.geom.hull.L,'W',P.geom.hull.W,'H',P.geom.hull.H);
K.geom.front=group(P.geom.front);K.geom.rear=group(P.geom.rear);
K.geom.midwing=wing(P.geom.midwing);
K.geom.prop=struct('length',P.geom.prop.length,'housing_diameter',P.geom.prop.housing_diameter);
K.fixed_prop=struct('length',P.fixed_prop.length,'housing_diameter',P.fixed_prop.housing_diameter);
K.rudder=struct('chord',P.rudder.chord,'span',P.rudder.span,'position_b',P.rudder.position_b);
end
function g=group(in)
g.arm=struct('L',in.arm.L,'W',in.arm.W,'H',in.arm.H);g.wing=wing(in.wing);
end
function w=wing(in)
w=struct('chord',in.chord,'span',in.span,'thickness',in.thickness);
end
