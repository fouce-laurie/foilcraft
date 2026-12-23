function T=validate_equivalent_trajectory()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();out=fullfile(root,'output','equivalent_optimization_v14');
B=load(fullfile(out,'baseline_trajectory.mat'));rows=zeros(numel(B.cases),6);traces=cell(numel(B.cases),1);load_ok=false(numel(B.cases),1);
for k=1:numel(B.cases)
 old=B.cases(k).P;Q=auv_parameters(old);xx=B.cases(k).x;cc=B.cases(k).c;
 % This historical fixture predates the intentionally expanded STL table.
 Q.buoy.lookup_path=fullfile(root,'tests','reference','buoyancy_lookup_original.mat');
 Q.transition.stowed_shield_enable=false; % Historical fixture predates the hardware shielding correction.
 % Restore the fixture's beyond-tip location only for this historical check.
 % Production parameters continue to mount the rudder at 75% of the rod.
 if isfield(old.glide_tail,'offset_rear_tip_local')
  Q.glide_tail.mount_fraction=1;Q.glide_tail.mount_offset_local=old.glide_tail.offset_rear_tip_local(:);
 end
 Q=auv_parameters(Q);
 X=zeros(numel(xx),B.N);L=zeros(6,B.N);M=zeros(6,6,B.N);R=zeros(6,6,B.N);
 for j=1:B.N
  [xx,d]=auv_step(xx,cc,B.dt,Q,(j-1)*B.dt);cc=d.command;Q.transition=d.transition_next;
  X(:,j)=xx;L(:,j)=d.total_wrench_b+d.inertial_wrench_b;M(:,:,j)=d.matrices.M;R(:,:,j)=d.matrices.water_mass_configuration_rate;
 end
 a=B.traces{k};D=X-a.state;
 % Analytic removal of odd-moment roundoff passes through the original
 % finite-difference inertia-rate calculation. Compare loads with 10 micro
 % absolute units plus 1 ppm per component; keep the state limit unchanged.
 load_ok(k)=all(abs(L-a.wrench)<=1e-5+1e-6*abs(a.wrench),'all');
 rows(k,:)=[max(abs(D),[],'all'),max(vecnorm(D(1:3,:))),rad2deg(max(vecnorm(D(4:6,:)))),max(abs(L-a.wrench),[],'all'),max(abs(M-a.mass_matrix),[],'all'),max(abs(R-a.water_rate),[],'all')];
 traces{k}=struct('state',X,'wrench',L,'mass_matrix',M,'water_rate',R);
 fprintf('EQUIVALENT_TRAJECTORY %s: state %.4g, position %.4g m, attitude %.4g deg, load %.4g, M %.4g, rate %.4g\n',B.cases(k).name,rows(k,:));
end
T=array2table(rows,'VariableNames',{'state_error','position_error_m','angle_error_deg','wrench_error','matrix_error','water_rate_error'});
T=addvars(T,{B.cases.name}','Before',1,'NewVariableNames','scenario');disp(T);
save(fullfile(out,'trajectory.mat'),'T','traces');writetable(T,fullfile(out,'trajectory.csv'));
assert(all(T.state_error<1e-7) && all(load_ok),'V14:EquivalentTrajectory','Equivalent optimization changed trajectory beyond numerical tolerance.');
end
