function report=test_full_pose_lookup(candidate,original)
root=fileparts(fileparts(mfilename('fullpath')));
if nargin<1,candidate=fullfile(root,'data','buoyancy_lookup.mat');end
if nargin<2,original=fullfile(root,'tests','reference','buoyancy_lookup_original.mat');end
P=auv_parameters();P.buoy.lookup_path=candidate;P.geom.lateral_symmetry_enable=false;
T=auv_load_buoyancy_lookup(candidate);data=load(original,'lookup');old=data.lookup;
assert(T.pitch_axis(1)==-90 && T.pitch_axis(end)==90 && ...
 T.roll_axis(1)==-180 && T.roll_axis(end)==180 && T.periodic_full_attitude);
[a,ip]=ismember(old.pitch_axis,T.pitch_axis);[b,ir]=ismember(old.roll_axis,T.roll_axis);[c,ih]=ismember(old.height_axis,T.height_axis);
assert(all(a) && all(b) && all(c));
assert(isequaln(old.volume_grid,T.volume_grid(ip,ir,ih)) && ...
 isequaln(old.moment_body_grid,T.moment_body_grid(ip,ir,ih,:)),'V14:OriginalSlices','Original nodes changed.');
mesh=auv_load_displacement_mesh(P.buoy.mesh_path,P.buoy.mesh_length_scale,P.buoy.body_origin_mesh);
rng(1414);N=3000;errors=zeros(N,4);samples=zeros(N,7);interpolated=zeros(N,4);poses=zeros(6,N);equivalent_error=0;max_cb=0;
for k=1:N
 if k<=20,angles=[-90+9*(k-1);-180+18*(k-1)];else,angles=[-90+180*rand;-180+360*rand];end
 pitch=angles(1);roll=angles(2);n=[-sind(pitch);cosd(pitch)*sind(roll);cosd(pitch)*cosd(roll)];
 vertical=mesh.vertices_b(:,1)*n(1)+mesh.vertices_b(:,2)*n(2)+mesh.vertices_b(:,3)*n(3);
 span=max(vertical)-min(vertical);h=rand*span;
 eta=[0;0;h-max(vertical);deg2rad(roll);deg2rad(pitch);0];
 [v,cb,~,meta]=auv_lookup_buoyancy(eta,P);[exact,ecb]=auv_mesh_buoyancy(eta,P);
 assert(meta.inside_table_angles && meta.mesh_blend_weight==0);
 mom=zeros(3,1);em=mom;if v>0,mom=v*cb;end;if exact>0,em=exact*ecb;end
 dv=v-exact;dm=mom-em;errors(k,:)=[abs(dv),norm(dm,Inf),abs(dv)*P.env.rho*P.env.g,norm(cross(dm,n))*P.env.rho*P.env.g];
 if min(v,exact)>.05*mesh.full_volume,max_cb=max(max_cb,norm(cb-ecb));end
 samples(k,:)=[pitch,roll,h,exact,ecb'];
 interpolated(k,:)=[v,mom'];poses(:,k)=eta;
 if k<=100
  e=eta;e(4)=e(4)+4*pi;e(5)=e(5)-2*pi;
  [vv,cc,~,mm]=auv_lookup_buoyancy(e,P);assert(mm.inside_table_angles && mm.mesh_blend_weight==0);
  if vv>0,equivalent_error=max(equivalent_error,max(abs([vv-v;vv*cc-mom])));end
  e=eta;e(4)=e(4)+pi;e(5)=pi-e(5);[vv,cc]=auv_lookup_buoyancy(e,P);
  if vv>0,equivalent_error=max(equivalent_error,max(abs([vv-v;vv*cc-mom])));end
 end
end
assert(equivalent_error<1e-12,'V14:EulerBranch','Equivalent Euler branches changed hydrostatics.');
oldP=P;oldP.buoy.lookup_path=original;model_errors=zeros(N,2);
for k=1:N
 [v,c]=auv_lookup_buoyancy(poses(:,k),oldP);m=zeros(3,1);if v>0,m=v*c;end
 p=poses(5,k);r=poses(4,k);n=[-sin(p);cos(p)*sin(r);cos(p)*cos(r)];
 model_errors(k,:)=[abs(v-interpolated(k,1)),norm(cross(m-interpolated(k,2:4)',n))]*P.env.rho*P.env.g;
end
inside=abs(samples(:,1))<=20 & abs(samples(:,2))<=20;
assert(max(model_errors(inside,:),[],'all')<1e-8,'V14:OriginalDomain','Original-domain interpolation changed.');
report=struct('passed',true,'samples',N,'original_nodes_exact',true,...
 'max_volume_error_m3',max(errors(:,1)),'max_volume_error_fraction_full',max(errors(:,1))/mesh.full_volume,...
 'rms_buoyancy_error_N',sqrt(mean(errors(:,3).^2)),'max_buoyancy_error_N',max(errors(:,3)),...
 'max_moment_error_Nm',max(errors(:,4)),'max_center_error_m_above_5pct_volume',max_cb,...
 'equivalent_attitude_error',equivalent_error,'outside_fallbacks',0,...
 'max_change_from_original_model_N',max(model_errors(:,1)),...
 'max_change_from_original_model_Nm',max(model_errors(:,2)),...
 'rms_change_from_original_model_N',sqrt(mean(model_errors(:,1).^2)));
out=fullfile(root,'output','lookup_expansion_v14');if ~exist(out,'dir'),mkdir(out);end
writetable(array2table(errors,'VariableNames',{'volume_m3','first_moment_m4','buoyancy_N','moment_Nm'}),fullfile(out,'interpolation_errors.csv'));
writetable(array2table(samples(1:32,:),'VariableNames',{'pitch_deg','roll_deg','height_m','volume_m3','cb_x','cb_y','cb_z'}),fullfile(out,'original_slicer_checks.csv'));
save(fullfile(out,'validation.mat'),'report','errors','samples','model_errors','interpolated','poses');disp(report);
end
