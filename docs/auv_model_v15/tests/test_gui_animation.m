function report=test_gui_animation()
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
c=auv_command();next=c;next.fold_front_deg=20;next.fold_rear_deg=20;
X=zeros(14,2);X(1,:)=[2 4];X(6,:)=[deg2rad(179),deg2rad(181)];
H=struct('time',[1 2],'state',X,'command',{{c,next}});saved=H;
[x,cmd,t]=auv_gui_animation_state(H,1.5);
assert(t==1.5 && abs(x(1)-3)<1e-12 && abs(x(6)-pi)<1e-12 && cmd.fold_front_deg==10);
assert(isequaln(saved,H));[x,~,t]=auv_gui_animation_state(H,10);assert(t==2 && isequal(x,X(:,2)));
[x,~,t]=auv_gui_animation_state(H,-1);assert(t==1 && isequal(x,X(:,1)));
% Gimbal-lock interpolation remains a valid rotation with finite public data.
H.state(4:6,:)=[.2 .4;pi/2-.01 pi/2+.01;.3 .5];
[x,~,~]=auv_gui_animation_state(H,1.5);assert(all(isfinite(x)));
% At 1 ms sampling the display delay reaches beyond the recent 17 samples.
H.time=0:.001:.1;H.state=zeros(14,numel(H.time));H.state(1,:)=H.time.^2;
H.command=repmat({c},1,numel(H.time));
[x,~,t]=auv_gui_animation_state(H,.0205);assert(t==.0205 && abs(x(1)-(.020^2+.021^2)/2)<1e-15);
report=struct('passed',true,'yaw_branch_short_arc',true,'no_history_mutation',true,'no_extrapolation',true);disp(report);
end
