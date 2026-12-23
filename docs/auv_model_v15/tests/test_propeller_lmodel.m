function report=test_propeller_lmodel()
% Published coefficient fixtures, normalization and meaningful operating limits.
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();
raw=P.prop;
p=raw;
p.KT0=.36;
p.thrust_scale=2.6;
p.lmodel.normalize_bollard_enable=true;
angles=[0 23.2 45 90];
fixtures=[.03240635151901324 .028447786298649573;...
 .43801250675012754 .16033407972937647;...
 .5739859217622207 .4987545225536877;...
 -.03240635151901309 1.0371522137013502];
for k=1:numel(angles)
 [cl,cd]=auv_propeller_lmodel_coefficients(deg2rad(angles(k)),raw);
 assert(norm([cl cd]-fixtures(k,:),Inf)<1e-12);
end
[cl,~]=auv_propeller_lmodel_coefficients(deg2rad(raw.lmodel.lift_offset_deg),raw);assert(abs(cl)<1e-14);
[~,cd]=auv_propeller_lmodel_coefficients(deg2rad(raw.lmodel.drag_offset_deg),raw);assert(cd==raw.lmodel.CD_min);
[~,cd]=auv_propeller_lmodel_coefficients(deg2rad(raw.lmodel.drag_offset_deg+90),raw);assert(abs(cd-raw.lmodel.CD_max)<1e-14);
% Independent angle offsets must affect the respective curve only.
changed=raw;changed.lmodel.lift_offset_deg=0;
[a,b]=auv_propeller_lmodel_coefficients(.2,raw);[c,d]=auv_propeller_lmodel_coefficients(.2,changed);
assert(a~=c && b==d);
changed=raw;changed.lmodel.drag_offset_deg=0;
[c,d]=auv_propeller_lmodel_coefficients(.2,changed);assert(a==c && b~=d);
D=P.geom.prop.diameter;rho=P.env.rho;n=50;
f=auv_propeller_empirical(0,0,n,D,rho,p);
assert(abs(f.thrust_N-p.thrust_scale*rho*D^4*p.KT0*n^2)<1e-10);
assert(abs(f.shaft_torque_Nm-p.torque_scale*rho*D^5*p.KQ0*n^2)<1e-10);
raw_static=auv_propeller_empirical(0,0,n,D,rho,raw);assert(abs(raw_static.thrust_N-f.thrust_N)>1);
% Preserve the preceding empirical branch, independently of L-model defaults.
simple=p;simple.lmodel.enable=false;
f=auv_propeller_empirical(3,0,n,D,rho,simple);
assert(abs(f.thrust_N-336.199873028182)<1e-9 && abs(f.shaft_torque_Nm-8.01648724577929)<1e-10);
zero_thrust=fzero(@(v)load_component(v,1),[0 12]);
zero_torque=fzero(@(v)load_component(v,2),[0 12]);
assert(zero_thrust>0 && zero_torque>zero_thrust);
speeds=linspace(0,12,121);trace=zeros(numel(speeds),6);peak_efficiency=0;
for k=1:numel(speeds)
 v=speeds(k);f=auv_propeller_empirical(v,0,n,D,rho,p);g=auv_propeller_empirical(v,0,n,D,rho,simple);
 power=2*pi*n*f.shaft_torque_Nm;eta=NaN;
 if f.thrust_N>0 && power>0,eta=f.thrust_N*v/power;peak_efficiency=max(peak_efficiency,eta);end
 trace(k,:)=[v f.thrust_N f.shaft_torque_Nm eta g.thrust_N g.shaft_torque_Nm];
end
assert(peak_efficiency>0 && peak_efficiency<1);
% Invalid static normalization is rejected at the public parameter boundary.
bad=P;bad.prop.lmodel.lift_offset_deg=bad.prop.lmodel.pitch_deg;rejected=false;
try,auv_parameters(bad);catch e,rejected=strcmp(e.identifier,'V14:LModelNormalization');end
assert(rejected);
out=fullfile(root,'output','propeller_lmodel');if ~exist(out,'dir'),mkdir(out);end
writetable(array2table(trace,'VariableNames',{'axial_inflow_m_s','thrust_N','shaft_torque_Nm','efficiency','previous_thrust_N','previous_shaft_torque_Nm'}),fullfile(out,'curve_3000rpm.csv'));
fig=figure('Visible','off');tiledlayout(2,1);
nexttile;plot(speeds,trace(:,2),'LineWidth',1.5);hold on;plot(speeds,trace(:,5),'--','LineWidth',1.2);yline(0);grid on;
legend('L-model, static normalized','Previous empirical');ylabel('Thrust / N');title('Model predictions: 3000 rpm, fully submerged');
nexttile;plot(speeds,trace(:,3),'LineWidth',1.5);hold on;plot(speeds,trace(:,6),'--','LineWidth',1.2);yline(0);grid on;
ylabel('Shaft torque / N m');xlabel('Axial inflow / m s^{-1}');
exportgraphics(fig,fullfile(out,'curve_3000rpm.png'),'Resolution',160);close(fig);
report=struct('passed',true,'published_coefficient_fixtures',true,'independent_offsets',true,...
 'static_normalization',true,'previous_empirical_preserved',true,'zero_thrust_speed_m_s',zero_thrust,...
 'zero_torque_speed_m_s',zero_torque,'peak_predicted_efficiency',peak_efficiency);
save(fullfile(out,'checks.mat'),'report');disp(report);
 function value=load_component(v,index)
  force=auv_propeller_empirical(v,0,n,D,rho,p);values=[force.thrust_N force.shaft_torque_Nm];value=values(index);
 end
end
