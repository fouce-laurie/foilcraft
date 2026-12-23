function K=auv_rhs_numeric_parameters(P)
% Numeric-only inputs for the compiled standard RHS; callbacks stay in MATLAB.
names={'env','geom','mass','midwing','fixed_prop','piston','hydro','surface','unified',...
 'prop','prop_loss','rudder','glide_tail','fold','transition','air','test','flood'};
K=struct();for j=1:numel(names),K.(names{j})=P.(names{j});end
[K.prop,K.fixed_prop]=matching_fields(K.prop,K.fixed_prop);
if ~isfield(K.glide_tail,'span'),K.glide_tail.span=K.glide_tail.area/max(K.glide_tail.chord,1e-6);end
[K.rudder,K.glide_tail]=matching_fields(K.rudder,K.glide_tail);
K.geom.midwing.area_each=P.midwing.area_each;
K.geom.midwing.area_each_user_override=P.midwing.area_each_user_override;
K.buoy=struct('waterline_depth',P.buoy.waterline_depth);
K.model=struct('exact_acceleration_enable',true);
K.main_parameters=auv_compiled_force_parameters(P);
K.main_wings=K.main_parameters.main_wings;K.wave=K.main_parameters.wave;
[K.execution.side_hydro,K.execution.side_parameters]=auv_foil_batch_numeric_parameters(P.hydro.midwing,P);
Q=P;A=P.added_mass;
A.hull_diagonal=auv_added_mass_ellipsoid([P.geom.hull.L;P.geom.hull.W;P.geom.hull.H],P.env.rho);
A.pod_diagonal=auv_added_mass_ellipsoid([P.geom.prop.length;P.geom.prop.housing_diameter;P.geom.prop.housing_diameter],P.env.rho);
A.fixed_pod_diagonal=auv_added_mass_ellipsoid([P.fixed_prop.length;P.fixed_prop.housing_diameter;P.fixed_prop.housing_diameter],P.env.rho);
Q.added_mass=A;K.added_parameters=auv_added_mass_numeric_parameters(Q);
e=struct('buoyancy_tau',zeros(6,1),'immersion',0,'geometric_wrench_b',zeros(6,1),...
 'water',struct('mass_kg',0,'center_b',zeros(3,1),'inertia_O',zeros(3)),...
 'momentum_wrench_b',zeros(6,1),'water_mass_matrix_rate',zeros(6),...
 'water_mass_configuration_rate',zeros(6),'volume_rate_m3_s',0,'air_content_rate_m3_s',0);
K.evaluation=struct('context',auv_force_context(zeros(12,1),auv_command(),P),'environment',e);
end

function [a,b]=matching_fields(a,b)
names=fieldnames(b);for j=1:numel(names),if ~isfield(a,names{j}),a.(names{j})=b.(names{j});end;end
names=fieldnames(a);for j=1:numel(names),if ~isfield(b,names{j}),b.(names{j})=a.(names{j});end;end
b=orderfields(b,a);
end

function diagonal=auv_added_mass_ellipsoid(dimensions,rho)
% AUV_ADDED_MASS_ELLIPSOID Ideal-fluid inertia at a triaxial ellipsoid centre.
% dimensions are full axis lengths [m]; outputs [kg; kg m^2].
% Lamb shape integrals, Simpson quadrature after mapping [0,infinity) to [0,1].
assert(numel(dimensions)==3 && all(isfinite(dimensions(:))) && all(dimensions(:)>0),...
    'V11:AddedMassGeometry','Ellipsoid dimensions must be finite and positive.');
assert(isscalar(rho) && isfinite(rho) && rho>0,'V11:AddedMassDensity','Invalid fluid density.');
persistent keys values
key=[dimensions(:);rho]';
if isempty(keys),keys=zeros(0,4);values=zeros(0,6);end
for k=1:size(keys,1)
    if isequal(keys(k,:),key),diagonal=values(k,:)';return;end
end
a=dimensions(:)/2; s=min(a); alpha=zeros(3,1); n=256;
for k=1:n-1
    t=k/n; lambda=s^2*(t/(1-t))^2;
    derivative=2*s^2*t/(1-t)^3;
    integrand=prod(a)*derivative./((a.^2+lambda)*sqrt(prod(a.^2+lambda)));
    weight=2; if mod(k,2)==1,weight=4;end
    alpha=alpha+weight*integrand/(3*n);
end
alpha=2*alpha/sum(alpha); % exact sum rule; controls quadrature roundoff
fluid_mass=rho*4*pi*prod(a)/3;
diagonal=zeros(6,1);diagonal(1:3)=fluid_mass*alpha./(2-alpha);
pairs=[2 3;3 1;1 2];
for axis=1:3
    i=pairs(axis,1);j=pairs(axis,2);difference=a(i)^2-a(j)^2;
    if abs(difference)>1e-7*max(a(i)^2,a(j)^2)
        shape=alpha(j)-alpha(i);
        denominator=2*difference-(a(i)^2+a(j)^2)*shape;
        diagonal(axis+3)=fluid_mass/5*difference^2*shape/denominator;
    end
end
assert(all(isfinite(diagonal)) && all(diagonal>=0),'V11:AddedMassEllipsoid','Invalid shape integral.');
if size(keys,1)>=32,keys=keys(2:end,:);values=values(2:end,:);end
keys(end+1,:)=key;values(end+1,:)=diagonal';
end
