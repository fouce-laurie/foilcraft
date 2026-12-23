function [points,area_weights,load_weights,wet_center,load_center]=auv_wing_strip_quadrature(c,b,t,n,H,nx,ny,offset)
% V14 sparse spatial rule; exact polygon area and first load moments.
% Coordinates are normalized by chord/span for well-conditioned moments.
% Wet thickness fraction is the original clipped linear ramp, not a switch.
% offset=0: uniform chord load; offset=+/-0.25: quadratic chord profile.
% Area-only nodes preserve geometric moments independently of load nodes.
% These nodes carry zero load; each wet cell has just one force sample.
points=zeros(0,2);area_weights=zeros(0,1);load_weights=zeros(0,1);
wet_center=nan(2,1);load_center=nan(2,1);
n=n(:);slope=[n(1)*c;n(2)*b];a=abs(n(3))*t/2;
if H+sum(abs(slope))/2<=-a,return;end
profile=[1;0;0];
if offset~=0,profile=[.75;3*sign(offset);3];end
total_area=0;total_load=0;first_area=zeros(2,1);first_load=zeros(2,1);
for ix=1:nx
 x0=-.5+(ix-1)/nx;x1=-.5+ix/nx;
 for iy=1:ny
  y0=-.5+(iy-1)/ny;y1=-.5+iy/ny;
  rect=[x0 y0;x1 y0;x1 y1;x0 y1];depth=H+rect*slope;
  if max(depth)<=-a,continue;end
  if min(depth)>=a
   M=rectangle_moments(x0,x1,y0,y1);
  else
   % Integrate the full-wet polygon and the linear-thickness polygon.
   full=clip(rect,slope,H,a,true);
   M=polygon_moments(full);
   if a>0
    transition=clip(rect,slope,H,-a,true);
    transition=clip(transition,slope,H,a,false);
    T=polygon_moments(transition);
    for p=0:3
     for q=0:1
      if p+q<=3
       extra=(H+a)*T(p+1,q+1)+slope(1)*T(p+2,q+1);
       if q<2,extra=extra+slope(2)*T(p+1,q+2);end
       M(p+1,q+1)=M(p+1,q+1)+extra/(2*a);
      end
     end
    end
   end
  end
  A=M(1,1);if A<=1e-16/(nx*ny),continue;end
  L=profile'*M(1:3,1);if L<=1e-16/(nx*ny),continue;end
  ca=[c*M(2,1);b*M(1,2)]/A;
  cl=[c*(profile'*M(2:4,1));b*(profile'*M(1:3,2))]/L;
  total_area=total_area+A;total_load=total_load+L;
  first_area=first_area+A*ca;first_load=first_load+L*cl;
  if offset==0
   points=[points;ca'];area_weights=[area_weights;A];load_weights=[load_weights;L]; %#ok<AGROW>
  else
   points=[points;ca';cl'];area_weights=[area_weights;A;0];load_weights=[load_weights;0;L]; %#ok<AGROW>
  end
 end
end
if total_area>0,wet_center=first_area/total_area;end
if total_load>0,load_center=first_load/total_load;end
end

function M=rectangle_moments(x0,x1,y0,y1)
M=zeros(5,3);
for p=0:4
 for q=0:2
  if p+q<=4
   M(p+1,q+1)=(x1^(p+1)-x0^(p+1))/(p+1)*(y1^(q+1)-y0^(q+1))/(q+1);
  end
 end
end
end

function M=polygon_moments(poly)
% Green's theorem: integral x^p*y^q dA = integral x^(p+1)*y^q dy/(p+1).
% Polynomial edge antiderivatives, with no spatial quadrature points.
M=zeros(5,3);N=size(poly,1);if N<3,return;end
for e=1:N
 j=mod(e,N)+1;x=poly(e,1);y=poly(e,2);
 dx=poly(j,1)-x;dy=poly(j,2)-y;
 for p=0:4
  for q=0:2
   if p+q>4,continue;end
   edge=0;cx=1;
   for i=0:p+1
    cy=1;
    for k=0:q
     edge=edge+cx*cy*x^(p+1-i)*dx^i*y^(q-k)*dy^k/(i+k+1);
     if k<q,cy=cy*(q-k)/(k+1);end
    end
    if i<p+1,cx=cx*(p+1-i)/(i+1);end
   end
   M(p+1,q+1)=M(p+1,q+1)+dy*edge/(p+1);
  end
 end
end
end

function out=clip(poly,n,H,bound,lower)
out=zeros(0,2);if isempty(poly),return;end
previous=poly(end,:);dp=H+previous*n-bound;
if ~lower,dp=-dp;end
for j=1:size(poly,1)
 current=poly(j,:);dc=H+current*n-bound;if ~lower,dc=-dc;end
 if (dc>=0)~=(dp>=0)
  out=[out;previous+(current-previous)*dp/(dp-dc)]; %#ok<AGROW>
 end
 if dc>=0,out=[out;current];end %#ok<AGROW>
 previous=current;dp=dc;
end
end
