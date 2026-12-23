function validate_partial_batch()
deploy=fileparts(fileparts(which('v14_worker')));root=fileparts(deploy);
addpath(root);addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();
P=auv_parameters();c=auv_command();x=auv_flood_initialize(zeros(12,1),P);
report=struct('passed',true,'cases',[],'binary_sha256',binary_hash(which('v14_native_step')));
for j=1:8
 Q=P;y=x;u=c;
 switch j
 case 1,y(3)=1;u.pump_front=0;u.pump_rear=0;
 case 2,y(3)=2;y(7)=1.5;u.folding_prop_rpm=2000;u.fixed_prop_rpm=1500;u.pump_front=1;u.pump_rear=.5;
 case 3,y(3)=.1;y(4:6)=[.1;-.12;.4];y(7:12)=[1;.03;-.04;.05;.06;-.07];y(13:14)=P.flood.capacity_m3*.5;u.fold_front_deg=30;u.fold_rear_deg=30;u.side_wing_rotation_deg=[2;-3];u.main_flap_deg=[2;-1;-3;1];
 case 4,y(3)=2;u.fold_front_deg=50;u.fold_rear_deg=50;Q.transition.fold_rate_f=.03;Q.transition.fold_rate_r=.03;
 case 5,y(3)=.1;y(5)=deg2rad(20.5);
 case 6,y(3)=2;y(4)=deg2rad(19.99);y(10)=.2;
 case 7,y(3)=.1;y(5)=deg2rad(89);
 case 8,y(3)=1;Q.env.current_n=[.1;-.2;.03];Q.test.external_wrench_b=[10;20;30;1;2;3];
 end
 Q=auv_parameters(Q);R=Q;R.model.compiled_kernels_enable=false;ref=y;original_command=u;time=0;
 count=8;if j>=5,count=2;end
 tic;[fast,d,samples,final,t]=v14_partial_native_batch(y,u,.02,Q,time,count);fast_s=toc;
 tic;
 for k=1:count
  [ref,rd]=auv_step(ref,original_command,.02,R,time);time=time+.02;original_command=rd.command;R.transition=rd.transition_next;
 end
 reference_s=toc;
 assert(all(isfinite(fast)) && all(isfinite(ref)));
 error=max(abs(fast-ref));wrench=max(abs(d.total_wrench_b-rd.total_wrench_b));matrix=max(abs(d.matrices.M(:)-rd.matrices.M(:)));
 native=isfield(d,'native_partial_batch') && d.native_partial_batch;
 row=struct('index',j,'state_error',error,'wrench_error',wrench,'matrix_error',matrix,'native_batch',native,'fast_s',fast_s,'reference_s',reference_s,'rtf',(.02*count)/fast_s);disp(row);
 assert(error<1e-8 && wrench<1e-5 && matrix<1e-5 && numel(samples)==count && abs(t-.02*count)<1e-12);
 assert(native);
 report.cases=[report.cases;row];
end
fid=fopen(fullfile(deploy,'results/partial_batch_validation.json'),'w');fprintf(fid,'%s',jsonencode(report));fclose(fid);
end
function value=binary_hash(path)
fid=fopen(path,'rb');bytes=fread(fid,Inf,'*uint8');fclose(fid);value=hash('sha256',char(bytes'));
end
