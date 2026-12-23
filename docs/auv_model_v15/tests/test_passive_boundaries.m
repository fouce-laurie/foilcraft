function report=test_passive_boundaries()
% 核验被动力的干湿端点、耗散性，以及舱水记账不会误缩放外部水阻。
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();c=auv_command();x=auv_flood_initialize(zeros(12,1),P);
c.fold_front_deg=50;c.fold_rear_deg=50; % Exposed mechanisms; stowed boundary is tested separately.
x(3)=5;x(7:12)=[1;.1;.2;.01;.03;-.02];
models={@auv_force_hull_damping,@auv_force_struts};
for k=1:numel(models)
 T=models{k}(x,c,P,0);assert(norm(T)>0 && T'*x(7:12)<=1e-9);
 y=x;y(13)=0;y(14)=P.flood.capacity_m3;
 assert(norm(T-models{k}(y,c,P,0))<1e-10);
 y=x;y(3)=-5;assert(norm(models{k}(y,c,P,0))==0);
end
assert(norm(auv_force_air_drag(x,c,P,0))==0);
x(3)=-5;T=auv_force_air_drag(x,c,P,0);assert(norm(T)>0 && T'*x(7:12)<0);
report=struct('passed',true,'water_drag_dissipative',true,'water_volume_independent',true,'air_water_endpoints',true);disp(report);
end
