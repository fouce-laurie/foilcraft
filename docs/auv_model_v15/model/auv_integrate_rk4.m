function state=auv_integrate_rk4(state,Ts,max_step,rhs)
% Quaternion RK4 internally; public body/Euler state plus optional physical tail states.
% rhs(state,time) supplies physical body acceleration. Euler rates are ignored.
validateattributes(Ts,{'numeric'},{'scalar','finite','positive'});
a=state(4:6)/2;p=a(1);t=a(2);y=a(3);
q=[cos(p)*cos(t)*cos(y)+sin(p)*sin(t)*sin(y);...
    sin(p)*cos(t)*cos(y)-cos(p)*sin(t)*sin(y);...
    cos(p)*sin(t)*cos(y)+sin(p)*cos(t)*sin(y);...
    cos(p)*cos(t)*sin(y)-sin(p)*sin(t)*cos(y)];
z=[state(1:3);q;state(7:12);state(13:end)];reference=state(4:6);
n=max(1,ceil(Ts/max_step-1e-12));h=Ts/n;
for j=1:n
    time=(j-1)*h;
    k1=derivative(z,time);k2=derivative(z+h*k1/2,time+h/2);
    k3=derivative(z+h*k2/2,time+h/2);k4=derivative(z+h*k3,time+h);
    z=z+h*(k1+2*k2+2*k3+k4)/6;z(4:7)=z(4:7)/norm(z(4:7));
    state=decode(z,reference);reference=state(4:6);
end
    function dz=derivative(zz,time)
        x=decode(zz,reference);f=rhs(x,time);qq=zz(4:7);w=zz(11:13);
        qdot=.5*[-qq(2:4)'*w;qq(1)*w+cross(qq(2:4),w)];
        dz=[f(1:3);qdot;f(7:12);f(13:end)];
    end
end

function state=decode(z,reference)
q=z(4:7)/norm(z(4:7));w=q(1);x=q(2);y=q(3);v=q(4);
R=[1-2*(y*y+v*v),2*(x*y-w*v),2*(x*v+w*y);...
    2*(x*y+w*v),1-2*(x*x+v*v),2*(y*v-w*x);...
    2*(x*v-w*y),2*(y*v+w*x),1-2*(x*x+y*y)];
theta=asin(min(max(-R(3,1),-1),1));
if hypot(R(1,1),R(2,1))>1e-10
    a=[atan2(R(3,2),R(3,3));theta;atan2(R(2,1),R(1,1))];
else
    % At gimbal lock choose the previous yaw; orientation remains well defined.
    theta=sign(-R(3,1))*pi/2;
    yaw=reference(3);roll=atan2(R(1,2),R(2,2));
    if theta>0,roll=roll+yaw;else,roll=-roll-yaw;end
    a=[roll;theta;yaw];
end
b=[a(1)+pi;pi-a(2);a(3)+pi];
a=a+2*pi*round((reference-a)/(2*pi));b=b+2*pi*round((reference-b)/(2*pi));
if norm(b-reference)<norm(a-reference),a=b;end
state=[z(1:3);a;z(8:13);z(14:end)];
end
