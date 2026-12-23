function validate_leaves()
deploy=fileparts(fileparts(mfilename('fullpath')));root=fileparts(deploy);addpath(root);addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();
P=auv_parameters();c=auv_command();x=auv_flood_initialize(zeros(12,1),P);rows=[];
for j=1:6
 if j==2,x(3)=4;x(7)=1.5;c.main_flap_deg=[2;-1;-3;1];end
 if j==3,x(3)=.1;x(4:6)=[.1;-.12;.4];x(7:12)=[1;.03;-.04;.05;.06;-.07];x(13:14)=P.flood.capacity_m3*.5;c.fold_front_deg=30;c.fold_rear_deg=30;end
 if j==4,x(3)=2;x(4)=1.;x(5)=.5;end
 if j==5,P.main_wings.flap.input_mode='harmonic';P.main_wings.flap.amplitude_deg=[1;2;3;4];P.main_wings.flap.frequency_hz=ones(4,1);end
 if j==6,P.wave.height_m=.02;P.wave.period_s=2;P.wave.wavelength_m=6;P.main_wings.near.gain_Lw=zeros(4,1);P.main_wings.near.gain_Dw=zeros(4,1);end
 a=auv_force_context(x,c,P);K=auv_compiled_force_parameters(P);
 [t,d]=auv_force_main_wings(x,c,P,.1);[t2,d2]=v14_main_diagnostics(x(1:12),struct('main_flap_deg',c.main_flap_deg),K,.1,a);
 error=compare(d,d2,'');assert(max(abs(t-t2))<1e-7&&error<1e-7);
 [s,sd]=auv_force_struts(x,c,P,.1);[s2,sd2]=v14_struts(x(1:12),K,a);se=compare(sd,sd2,'');assert(max(abs(s-s2))<1e-7&&se<1e-7);
 row=struct('case',j,'main_force',max(abs(t-t2)),'main_detail',error,'strut_force',max(abs(s-s2)),'strut_detail',se);rows=[rows;row];disp(row);
end
report=struct('passed',true,'cases',rows);fid=fopen(fullfile(deploy,'results','leaves_validation.json'),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);
end
function err=compare(a,b,path)
err=0;if isstruct(a)
 names=fieldnames(a);assert(isequal(sort(names),sort(fieldnames(b))),['fields ' path]);for j=1:numel(names),n=names{j};err=max(err,compare(a.(n),b.(n),[path '.' n]));end
elseif isnumeric(a)||islogical(a)
 assert(isequal(size(a),size(b)),['shape ' path]);assert(isequal(isnan(a),isnan(b)),['nan ' path]);v=abs(double(a(:))-double(b(:)));v(~isfinite(v))=0;if ~isempty(v),err=max(v);end
else,assert(isequal(a,b),['text ' path]);end
end
