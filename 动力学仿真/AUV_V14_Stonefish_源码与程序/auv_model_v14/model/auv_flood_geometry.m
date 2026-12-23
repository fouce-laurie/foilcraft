function [V,first,second,cut]=auv_flood_geometry(d,normal,volume)
% Same box, linear half-space and 38-step liquid-level search as the reference.
% Clip its six known oriented faces, then close with the water-plane polygon.
% This removes the convex-hull search; tetrahedron moment formulas are unchanged.
signs=[-1 -1 -1;1 -1 -1;-1 1 -1;1 1 -1;-1 -1 1;1 -1 1;-1 1 1;1 1 1];
vertices=signs.*d(:)'/2;proj=vertices*normal;lo=min(proj);hi=max(proj);
widths=sort(abs(normal).*d(:));box_volume=prod(d);
for j=1:38
 cut=(lo+hi)/2;v=box_volume*box_fraction(widths,cut);
 if v>volume,lo=cut;else,hi=cut;end
end
cut=(lo+hi)/2;s=proj-cut;
faces=[1 3 4 2;5 6 8 7;1 2 6 5;3 7 8 4;1 5 7 3;2 4 8 6];
V=0;first=zeros(3,1);second=zeros(3);
for j=1:6
 poly=zeros(5,3);count=0;previous=faces(j,4);
 for k=1:4
  current=faces(j,k);
  if (s(previous)>=0)~=(s(current)>=0)
   count=count+1;
   poly(count,:)=vertices(previous,:)+s(previous)/(s(previous)-s(current))*(vertices(current,:)-vertices(previous,:));
  end
  if s(current)>=0,count=count+1;poly(count,:)=vertices(current,:);end
  previous=current;
 end
 for k=2:count-1
  [v,f,S]=triangle_moments(poly(1,:)',poly(k,:)',poly(k+1,:)');
  V=V+v;first=first+f;second=second+S;
 end
end
edges=[1 2;1 3;1 5;2 4;2 6;3 4;3 7;4 8;5 6;5 7;6 8;7 8];
cap=zeros(20,3);count=0;
for j=1:8
 if s(j)==0,count=count+1;cap(count,:)=vertices(j,:);end
end
for j=1:12
 a=edges(j,1);b=edges(j,2);
 if s(a)*s(b)<0
  count=count+1;cap(count,:)=vertices(a,:)+s(a)/(s(a)-s(b))*(vertices(b,:)-vertices(a,:));
 end
end
if count>=3
 center=sum(cap(1:count,:),1)/count;
 axis=[1;0;0];if abs(normal(1))>.8,axis=[0;1;0];end
 u=cross(normal,axis);u=u/norm(u);w=-cross(normal,u);
 relative=cap(1:count,:)-center;
 angles=atan2(relative*w,relative*u);[~,order]=sort(angles);
 for j=2:count-1
  [v,f,S]=triangle_moments(cap(order(1),:)',cap(order(j),:)',cap(order(j+1),:)');
  V=V+v;first=first+f;second=second+S;
 end
end
end

function [v,first,second]=triangle_moments(a,b,c)
v=dot(a,cross(b,c))/6;s=a+b+c;
first=v*s/4;second=v/20*(a*a'+b*b'+c*c'+s*s');
end

function f=box_fraction(w,cut)
total=sum(w);t=total/2-cut;
if t<=0,f=0;return;elseif t>=total,f=1;return;end
reflect=t>total/2;if reflect,t=total-t;end
f=(positive_mean(t,w(1),w(2))-positive_mean(t-w(3),w(1),w(2)))/w(3);
f=min(max(f,0),1);if reflect,f=1-f;end
end

function value=positive_mean(t,a,b)
if t<=0,value=0;
elseif t>=a+b,value=t-(a+b)/2;
elseif a==0,value=t*t/(2*b);
elseif t<=a,value=t^3/(6*a*b);
elseif t<=b,value=(3*t*t-3*a*t+a*a)/(6*b);
else,value=((3*t*t-3*a*t+a*a)-(t-b)^3/a)/(6*b);end
end
