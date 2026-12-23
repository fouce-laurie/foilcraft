function report=test_retained_water()
% 独立基础模块：质量守恒、重力/惯性一致性、滴落动量、舱水不重复及移动作用点。
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();c=auv_command();x=zeros(14,1);x(3)=9;x(13)=.02;
assert(~any(strcmp({P.dynamics.force_terms.name},'retained_water')));
w=auv_retained_water_initialize(P);w.volume_m3=[.0006;.0003;.0001];
[f,d]=auv_force_retained_water(x,c,P,0,w);assert(norm(f)==0 && d.mass_kg==0 && norm(d.mass_matrix)==0);
P.retained_water.enable=true;P=auv_parameters(P);
failed=false;try,auv_force_retained_water(x,c,P,0);catch e,failed=strcmp(e.identifier,'V14:RetainedWaterState');end
assert(failed); % 禁止每次受力计算时悄悄重新初始化水量。
[f,d]=auv_force_retained_water(x,c,P,0,w);rho=P.env.rho;mass=rho*sum(w.volume_m3);
assert(abs(d.mass_kg-mass)<1e-12 && norm(d.volume_rate_m3_s+w.volume_m3/2)<1e-14);
r=P.retained_water.positions_b*(rho*w.volume_m3)/mass;F=[0;0;mass*P.env.g];
assert(norm(d.center_b-r)<1e-12 && norm(d.gravity_wrench_b-[F;cross(r,F)])<1e-12);
assert(norm(f-d.gravity_wrench_b)<1e-12 && norm(sum(d.component_wrenches_b,2)-f)<1e-12);
assert(norm(d.mass_matrix-d.mass_matrix','fro')<1e-12 && min(eig(d.mass_matrix))>-1e-12);
% 舱水出水后归类为残水，但同一份水已在舱水模型内，新增质量/力均为0。
w.cabin_after_exit=true;[f1,d1]=auv_force_retained_water(x,c,P,0,w);
assert(isequal(f1,f) && isequal(d1.mass_matrix,d.mass_matrix));
assert(abs(d1.cabin_retained_mass_kg-.02*rho)<1e-12 && d1.cabin_added_mass_kg==0);
z=w;z.volume_m3(:)=0;[fz,dz]=auv_force_retained_water(x,c,P,0,z);
assert(norm(fz)==0 && norm(dz.mass_matrix)==0 && dz.cabin_retained_mass_kg>0);
% 当前模块不从模态、深度或时间推断出水；这些边界留待后续统一设计。
under=c;under.mode='underwater';f2=auv_force_retained_water(x,under,P,7,w);assert(isequal(f1,f2));
above=x;above(3)=-9;f3=auv_force_retained_water(above,c,P,100,w);assert(isequal(f1,f3));
% 纵倾时重力投影正确；绕固定原点O的力矩随作用点一致。
x(5)=.3;[~,d]=auv_force_retained_water(x,c,P,0,w);normal=[-sin(.3);0;cos(.3)];
assert(norm(d.gravity_wrench_b(1:3)-mass*P.env.g*normal)<1e-12);
% 等速平移并自由滴落：绝对动量通量与Mdot项相消，不产生虚假推进力。
x(4:6)=0;x(7:9)=[2;.3;-.4];[~,d]=auv_force_retained_water(x,c,P,0,w);
assert(norm(d.rhs_correction_b-d.gravity_wrench_b)<1e-10);
% 原地有向滴落：流失速度引起反作用，方向、力臂均保持一致。
w.outflow_relative_velocity_b=repmat([0;0;1],1,3);
[~,d]=auv_force_retained_water(x,c,P,0,w);drop=-rho*sum(d.outflow_m3_s)*[0;0;1];
assert(norm(d.rhs_correction_b(1:3)-d.gravity_wrench_b(1:3)-drop)<1e-10);
% 入流与出流在相同移动作用点处理；容量保护不会生成额外水。
w=auv_retained_water_initialize(P);w.volume_m3=P.retained_water.capacity_m3;w.inflow_m3_s=ones(3,1);
[~,d]=auv_force_retained_water(x,c,P,0,w);
assert(all(d.volume_rate_m3_s==0) && all(d.inflow_m3_s==d.outflow_m3_s));
w.volume_m3(:)=0;w.inflow_m3_s(:)=0;[~,d]=auv_force_retained_water(x,c,P,0,w);
assert(all(d.volume_rate_m3_s==0) && all(d.outflow_m3_s==0));
% 与基础艇组合求解，携水负担既改变重力又改变加速惯性。
x=zeros(14,1);x(13)=.02;w=auv_retained_water_initialize(P);w.volume_m3=[.0004;.0003;.0002];
P.retained_water.positions_b=zeros(3,3);w.positions_b=zeros(3,3);
[~,d]=auv_force_retained_water(x,c,P,0,w);Mbase=diag([10 10 10 2 2 2]);
external=[0;0;-100;0;0;0];acc=(Mbase+d.mass_matrix)\(external+d.rhs_correction_b);
assert(abs(acc(3)-(-100+d.mass_kg*P.env.g)/(10+d.mass_kg))<1e-12);
% 移动携水点：有限差分核对质量矩阵变化率。
w.positions_b=[1 0 -1;.2 0 -.2;-.1 .1 .3];w.velocity_b=repmat([.1;0;-.2],1,3);
w.acceleration_b=repmat([.03;.02;0],1,3);[~,d]=auv_force_retained_water(x,c,P,0,w);
dt=1e-5;wp=w;wm=w;wp.volume_m3=w.volume_m3+dt*d.volume_rate_m3_s;wm.volume_m3=w.volume_m3-dt*d.volume_rate_m3_s;
wp.positions_b=w.positions_b+dt*w.velocity_b;wm.positions_b=w.positions_b-dt*w.velocity_b;
wp.velocity_b=w.velocity_b+dt*w.acceleration_b;wm.velocity_b=w.velocity_b-dt*w.acceleration_b;
[~,dp]=auv_force_retained_water(x,c,P,dt,wp);[~,dm]=auv_force_retained_water(x,c,P,0,wm);
assert(norm((dp.mass_matrix-dm.mass_matrix)/(2*dt)-d.mass_matrix_rate,'fro')<1e-8);
assert(norm((dp.relative_momentum-dm.relative_momentum)/(2*dt)-d.relative_momentum_rate)<1e-8);
% 独立水量积分得到指数衰减；不得把初始化函数放在每步重置水量。
w=auv_retained_water_initialize(P);w.volume_m3=[.0005;.0004;.0003];initial=w.volume_m3;dt=.01;
for j=1:100
 k1=rate(w);u=w;u.volume_m3=w.volume_m3+dt*k1/2;k2=rate(u);
 u.volume_m3=w.volume_m3+dt*k2/2;k3=rate(u);u.volume_m3=w.volume_m3+dt*k3;k4=rate(u);
 w.volume_m3=w.volume_m3+dt*(k1+2*k2+2*k3+k4)/6;
end
assert(norm(w.volume_m3-initial*exp(-.5))<1e-13);
bad=w;bad.volume_m3(1)=-.01;failed=false;
try,auv_force_retained_water(x,c,P,0,bad);catch e,failed=strcmp(e.identifier,'V14:RetainedWaterState');end
assert(failed);
report=struct('pass',true,'external_volume_state',true,'cabin_not_duplicated',true,'boundaries_deferred',true);
disp('PASS: retained water state, drainage, momentum, mass/inertia, cabin accounting and deferred boundaries.');
    function dv=rate(water)
        [~,info]=auv_force_retained_water(x,c,P,0,water);dv=info.volume_rate_m3_s;
    end
end
