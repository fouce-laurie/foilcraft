function [tau,value]=v14_disturbance_force(state,time,wave)
cfg=v14_disturbance_config(wave);value=0;tau=zeros(6,1);
if ~cfg(1),return;end
value=cfg(2)*sin(2*pi*(time-cfg(4))/cfg(3));
phi=state(4);theta=state(5);
tau(1:3)=[-sin(theta);cos(theta)*sin(phi);cos(theta)*cos(phi)]*value;
end
