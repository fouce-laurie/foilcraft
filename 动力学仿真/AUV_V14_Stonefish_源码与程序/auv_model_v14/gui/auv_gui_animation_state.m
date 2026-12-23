function [x,c,t]=auv_gui_animation_state(history,requested_time)
% Display-only interpolation of completed samples; never extrapolate/history-edit.
times=history.time;t=min(max(requested_time,times(1)),times(end));
last=numel(times);first=max(1,last-16);
if t<times(first)
 % A small sample period or restored session can place the playback buffer
 % earlier than the recent window. Locate its real interval, never extend it.
 low=1;high=first;
 while low<high
  middle=ceil((low+high)/2);
  if times(middle)<=t,low=middle;else,high=middle-1;end
 end
 j=low;
else
 j=find(times(first:last)<=t,1,'last')+first-1;
end
x=history.state(:,j);c=history.command{j};
if j==last || t==times(j),return;end
w=(t-times(j))/(times(j+1)-times(j));next=history.state(:,j+1);
x=(1-w)*x+w*next;
% Interpolate orientation on SO(3), preserving a nearby Euler branch.
qa=quaternion(history.state(4:6,j));qb=quaternion(next(4:6));d=qa'*qb;
if d<0,qb=-qb;d=-d;end
if d>.9995,q=(1-w)*qa+w*qb;
else,angle=acos(min(d,1));q=(sin((1-w)*angle)*qa+sin(w*angle)*qb)/sin(angle);end
q=q/norm(q);a=q(1);b=q(2);e=q(3);f=q(4);
R=[1-2*(e*e+f*f),2*(b*e-a*f),2*(b*f+a*e);...
 2*(b*e+a*f),1-2*(b*b+f*f),2*(e*f-a*b);...
 2*(b*f-a*e),2*(e*f+a*b),1-2*(b*b+e*e)];
theta=asin(min(max(-R(3,1),-1),1));reference=history.state(4:6,j);
if hypot(R(1,1),R(2,1))>1e-10
 angles=[atan2(R(3,2),R(3,3));theta;atan2(R(2,1),R(1,1))];
else
 yaw=reference(3);roll=atan2(R(1,2),R(2,2));
 if theta>0,roll=roll+yaw;else,roll=-roll-yaw;end
 angles=[roll;theta;yaw];
end
other=[angles(1)+pi;pi-angles(2);angles(3)+pi];
angles=angles+2*pi*round((reference-angles)/(2*pi));other=other+2*pi*round((reference-other)/(2*pi));
if norm(other-reference)<norm(angles-reference),angles=other;end;x(4:6)=angles;
next_command=history.command{j+1};fields={'fold_front_deg','fold_rear_deg','foil_incidence_deg','side_wing_rotation_deg'};
for k=1:numel(fields),name=fields{k};c.(name)=(1-w)*c.(name)+w*next_command.(name);end
end
function q=quaternion(angles)
v=angles/2;a=v(1);b=v(2);c=v(3);
q=[cos(a)*cos(b)*cos(c)+sin(a)*sin(b)*sin(c);...
 sin(a)*cos(b)*cos(c)-cos(a)*sin(b)*sin(c);...
 cos(a)*sin(b)*cos(c)+sin(a)*cos(b)*sin(c);...
 cos(a)*cos(b)*sin(c)-sin(a)*sin(b)*cos(c)];
end
