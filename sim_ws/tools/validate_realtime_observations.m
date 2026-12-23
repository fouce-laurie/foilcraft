function validate_realtime_observations()
deploy=fileparts(fileparts(which('v14_worker')));addpath(fileparts(deploy));addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();
P=auv_parameters();base=auv_command();initial=auv_flood_initialize(zeros(12,1),P);
report=struct('passed',true,'cases',[],'scope','Same original native RK4 sample; compact live sensors compared with full diagnostics');
for j=1:6
 Q=P;x=initial;c=base;x(3)=2;x(7)=1.5;c.folding_prop_rpm=900;c.fixed_prop_rpm=900;
 if j==2,x(3)=.1;x(4:6)=[.1;-.12;.4];x(13:14)=P.flood.capacity_m3*.5;c.fold_front_deg=30;c.fold_rear_deg=30;end
 if j==3,x(3)=-.6;x(7)=10;c.fold_front_deg=50;c.fold_rear_deg=50;c.main_flap_deg=[-5;-5;-4;-4];end
 if j==4,x(3)=.9;Q.env.current_n=[.1;-.2;.03];Q.test.external_wrench_b=[10;20;30;1;2;3];end
 if j==5,x(3)=2;c.fold_front_deg=30;c.fold_rear_deg=30;Q.transition.fold_rate_f=-.05;Q.transition.fold_rate_r=-.05;end
 if j==6,x(3)=.1;x(5)=deg2rad(20.5);end
 Q=auv_parameters(Q);
 tic;[a,full,sa,pa,ta]=v14_partial_native_batch(x,c,.02,Q,0,1,true);full_s=toc;
 tic;[b,live,sb,pb,tb]=v14_partial_native_batch(x,c,.02,Q,0,1,false);compact_s=toc;
 assert(isequal(a,b) && isequal(sa,sb) && isequal(pa.transition,pb.transition) && ta==tb);
 assert(isequal(full.fold_motion_next,live.fold_motion_next));
 assert(isequal(full.geometry,live.geometry));
 assert(isequal(full.flood.pump_available,live.flood.pump_available));
 assert(isequal(full.flood.pump_flows_m3_s,live.flood.pump_flows_m3_s));
 assert(full.flood.water.mass_kg==live.flood.water.mass_kg);
 assert(isequal(full.force_detail.terms.rudders.detail,live.force_detail.terms.rudders.detail));
 wrench=max(abs(full.total_wrench_b-live.total_wrench_b));acc=max(abs(full.body_acceleration-live.body_acceleration));
 assert(wrench<1e-5 && acc<1e-6);
 row=struct('case',j,'state_bits_equal',true,'sample_bits_equal',true,'geometry_bits_equal',true,'sensor_bits_equal',true,'rudder_bits_equal',true,'wrench_error',wrench,'acceleration_error',acc,'full_s',full_s,'compact_s',compact_s);disp(row);report.cases=[report.cases;row];
end
report.files=[];
for name={'v14_partial_native_batch.m','v14_realtime_diagnostics.m','v14_worker.m'}
 path=fullfile(deploy,'matlab',name{1});fid=fopen(path,'rb');bytes=fread(fid,Inf,'*uint8');fclose(fid);
 report.files=[report.files;struct('name',name{1},'sha256',hash('sha256',char(bytes')))];
end
fid=fopen(fullfile(deploy,'results/realtime_observation_validation.json'),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);
end
