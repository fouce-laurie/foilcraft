function [tau,aux,d]=auv_foil_batch_compiled(v,omega,r,R,hydro,foil,inc,activation,P,H,rdot,normal,fold_rate,points,weights)
% Same quadrature and polar as the scalar reference, evaluated in one batch.
S=foil.span*foil.chord;
if isfield(foil,'area_each_user_override') && foil.area_each_user_override,S=foil.area_each;end
validateattributes(S,{'numeric'},{'scalar','real','finite','nonnegative'});
tau=zeros(6,1);aux=zeros(3,1);wet=sum(weights);imm=activation*wet;
d=struct('V',0,'Vxz',0,'q',0,'S',S,'immersion',imm,'alpha_rad',0,'CL',0,'CD',0,...
 'KL',0,'KD',0,'post_stall',false,'speed_gate',0,'lift_N',0,'depth_H_m',NaN,'mu',NaN);
if ~hydro.enable || S<=0 || imm<=0,return;end
offset=R*[points';zeros(1,size(points,1))];position=r+offset;
velocity=v+cross_columns(omega,position)+rdot+cross_columns([0;fold_rate;0],offset);
local=R'*velocity;V=sqrt(sum(local.^2,1));Vxz=hypot(local(1,:),local(3,:));w=activation*weights';
active=V>=1e-9;planar=active & Vxz>=1e-9;
Fspan=R*[zeros(1,numel(w));-.5*P.env.rho*S*w.*hydro.Cy.*local(2,:).*abs(local(2,:)).*active;zeros(1,numel(w))];
F=Fspan;moment=cross_columns(position,Fspan);
if any(planar)
 vl=local(:,planar);speed=Vxz(planar);area_weight=w(planar);pos=position(:,planar);
 raw=hydro.incidence+inc+atan2(vl(3,:),vl(1,:));alpha=atan2(sin(raw),abs(cos(raw)));
 [CL,CD,xcp,stall]=lookup(alpha,hydro,P);
 gate=min(max((speed-P.hydro.min_speed)/max(P.hydro.foil_speed_blend_width,1e-6),0),1);gate=gate.^2.*(3-2*gate);
 q=.5*P.env.rho*speed.^2;depth=H+normal'*offset(:,planar);
 if P.surface.enable
  mu=max(depth,0)/max(foil.chord,1e-6);
  KL=min(max(1-(1-P.hydro.glide_KL_min)*exp(-mu/max(P.hydro.glide_KL_depth,1e-6)),P.hydro.glide_KL_min),1);
  KD=1+(P.hydro.glide_KD_surface-1)*exp(-mu/max(P.hydro.glide_KD_depth,1e-6));
  near=exp(-mu/max(P.unified.near_surface_drag_depth,1e-6));
  if P.surface.foil_empirical_enable
   [KL,CD]=polar(alpha,CL,CD,speed,depth,foil,hydro,P);KD=ones(size(KL));
  end
 else
  KL=ones(size(speed));KD=KL;near=zeros(size(speed));mu=nan(size(speed));depth=mu;
 end
 drag_weight=min(max(double(P.hydro.underwater_drag_enable)+(1-double(P.hydro.underwater_drag_enable))*near,0),1);
 L=q*S.*area_weight.*CL.*KL.*gate;D=drag_weight.*q*S.*area_weight.*CD.*KD.*gate;
 ff=R*([vl(3,:);zeros(size(speed));-vl(1,:)].*(L./speed)-[vl(1,:);zeros(size(speed));vl(3,:)].*(D./speed));
 force_position=pos;
 use_cp=isfinite(xcp);if isfield(hydro,'use_pressure_center_table') && ~hydro.use_pressure_center_table,use_cp(:)=false;end
 force_position(:,use_cp)=pos(:,use_cp)+R(:,1)*(P.hydro.foil.mac_le_offset+xcp(use_cp));
 mm=cross_columns(force_position,ff)+R(:,2)*(q*S.*area_weight*foil.chord*hydro.CM0.*gate);
 F(:,planar)=F(:,planar)+ff;moment(:,planar)=moment(:,planar)+mm;
 aux=[sum(L);sum(D);sum(weights(planar)'.*alpha)/wet];
 means=[V(planar);speed;q;alpha;CL;CD;KL;KD;gate;depth;mu]*(weights(planar)/wet);
 fields={'V','Vxz','q','alpha_rad','CL','CD','KL','KD','speed_gate','depth_H_m','mu'};
 for k=coder.unroll(1:numel(fields)),d.(fields{k})=means(k);end
 % Scalar diagnostics use V/Vxz before returning from a span-only point.
 d.V=d.V+sum(weights(~planar)'.*V(~planar))/wet;d.Vxz=d.Vxz+sum(weights(~planar)'.*Vxz(~planar))/wet;
 d.post_stall=stall(1);d.lift_N=aux(1);
else
 d.V=sum(weights'.*V)/wet;d.Vxz=sum(weights'.*Vxz)/wet;
end
tau=[sum(F,2);sum(moment,2)];
end

function c=cross_columns(a,b)
c=[a(2,:).*b(3,:)-a(3,:).*b(2,:);a(3,:).*b(1,:)-a(1,:).*b(3,:);a(1,:).*b(2,:)-a(2,:).*b(1,:)];
end

function [CL,CD,xcp,post]=lookup(alpha,h,P)
post=false(size(alpha));adeg=rad2deg(alpha);
use=P.hydro.foil_table_enable && (~isfield(h,'use_common_table') || h.use_common_table) && ...
 isfield(P.hydro,'foil_alpha_deg') && numel(P.hydro.foil_alpha_deg)>=2 && numel(P.hydro.foil_alpha_deg)==numel(P.hydro.foil_CL);
sym=isfield(P.hydro,'foil_table_enforce_symmetry') && P.hydro.foil_table_enforce_symmetry;
if use
 at=P.hydro.foil_alpha_deg(:);ct=P.hydro.foil_CL(:);limit=min(max(at),-min(at));query=min(max(adeg,-limit),limit);
 if sym,ap=abs(query);CL=sign(adeg).*(table(at,ct,ap)-table(at,ct,-ap))/2;
 else,CL=table(at,ct,query);end
 acl=deg2rad(limit);
else
 acl=h.alpha_stall;CL=h.CL_alpha*min(max(alpha,-acl),acl);
end
CL=min(max(CL,-h.CL_max),h.CL_max);mask=abs(alpha)>acl;
if any(mask)
 ss=sin(acl);cc=cos(acl);a=abs(alpha(mask));a2=(abs(CL(mask))-P.hydro.foil_CD90*ss*cc)*ss/max(cc*cc,1e-9);
 CL(mask)=sign(alpha(mask)).*(.5*P.hydro.foil_CD90*sin(2*a)+a2.*cos(a).^2./max(sin(a),1e-9));
 CL=min(max(CL,-h.CL_max),h.CL_max);post(mask)=true;
end
usecd=use && isfield(P.hydro,'foil_CD_alpha_deg') && isfield(P.hydro,'foil_CD') && ...
 numel(P.hydro.foil_CD_alpha_deg)>=2 && numel(P.hydro.foil_CD_alpha_deg)==numel(P.hydro.foil_CD);
if usecd
 at=P.hydro.foil_CD_alpha_deg(:);ct=P.hydro.foil_CD(:);limit=min(max(at),-min(at));query=min(max(adeg,-limit),limit);
 if sym,ap=abs(query);CD=(table(at,ct,ap)+table(at,ct,-ap))/2;
 else,CD=table(at,ct,query);end
 CD=max(CD,0);acd=deg2rad(limit);
else
 acd=acl;edge=min(max(h.CL_alpha*acd,-h.CL_max),h.CL_max);CD=h.CD0+h.K*CL.^2;CD(abs(alpha)>acd)=h.CD0+h.K*edge^2;
end
mask=abs(alpha)>acd;
if any(mask)
 b2=(CD(mask)-P.hydro.foil_CD90*sin(acd)^2)/max(cos(acd),1e-9);
 CD(mask)=max(P.hydro.foil_CD90*sin(abs(alpha(mask))).^2+b2.*cos(abs(alpha(mask))),0);post(mask)=true;
end
xcp=nan(size(alpha));
if isfield(P.hydro,'foil_xcp_alpha_deg') && isfield(P.hydro,'foil_xcp_from_mac_m') && numel(P.hydro.foil_xcp_alpha_deg)>=2 && numel(P.hydro.foil_xcp_alpha_deg)==numel(P.hydro.foil_xcp_from_mac_m)
 at=P.hydro.foil_xcp_alpha_deg(:);xcp=table(at,P.hydro.foil_xcp_from_mac_m(:),min(max(adeg,min(at)),max(at)));
end
end

function v=table(at,ct,q)
[at,ix]=sort(at);ct=ct(ix);v=interp1(at,ct,q,'linear');
end

function [KL,CD]=polar(alpha,CL,CD,V,H,f,h,P)
c=f.chord;mu=max(H,0)/c;Fr2=V.^2/(P.env.g*c);k=P.surface.foil_depth_coefficient;wave=P.surface.foil_wave_drag_scale;
validateattributes(k,{'numeric'},{'scalar','finite','positive'});validateattributes(wave,{'numeric'},{'scalar','finite','nonnegative'});
KB=(k*mu.^2+1)./(k*mu.^2+2);KF=1-exp(-.298-.433*sqrt(Fr2)-.544*mu);
Ri=1+(1+mu/(.2+.14*f.span/c)).^(-2);CDi=min(max(h.K,0)*CL.^2,max(CD-max(h.CD0,0),0));
t=min(max((abs(alpha)-h.alpha_stall)/max(pi/2-h.alpha_stall,1e-6),0),1);attached=1-t.^2.*(3-2*t);KL=1+attached.*(KB.*KF-1);
CD=max(CD+attached.*CDi.*(KL.^2.*Ri-1),0);half=max(f.thickness/2,1e-8*c);s=min(max((max(H,0)-half)/half,0),1);gate=s.^2.*(3-2*s);
mask=Fr2>1e-14 & gate>0;
CD(mask)=CD(mask)+wave*attached(mask).*gate(mask)*.5.*(CL(mask).*KL(mask)).^2./Fr2(mask).*exp(-2*mu(mask)./Fr2(mask));
end
