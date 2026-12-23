function f=auv_component_immersion(state,r,Q,size_b,P)
% V12旋转包络投影浸没率；不计算载荷。
if ~P.surface.enable,f=1;return;end
p=state(4);t=state(5);n=[-sin(t);cos(t)*sin(p);cos(t)*cos(p)];
depth=state(3)+n'*r-P.buoy.waterline_depth;
half=.5*sum(abs(n'*Q).*size_b(:)');
f=min(max((depth+half)/max(2*half,1e-6),0),1);
end
