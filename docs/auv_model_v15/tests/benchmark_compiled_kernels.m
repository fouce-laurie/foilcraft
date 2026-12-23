function T=benchmark_compiled_kernels()
% 同进程交替计时，仅切换V14编译开关；原有叶函数MEX两侧均开启。
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();c=auv_command();c.fixed_prop_rpm=1200;c.folding_prop_rpm=1200;
x=auv_flood_initialize(zeros(12,1),P);x(3)=3;x(7)=.6;
cases=struct('name',{'deep','surface','folding','large_attitude'},...
    'P',{P,P,auv_plan_fold_motion(c,50,2,P),P},'x',{x,x,x,x},'c',{c,c,c,c});
cases(2).x(3)=-P.flood.vent.position_b(3)-.01;cases(2).x(4:5)=[.03;-.06];
cases(2).x(13)=.4*P.flood.capacity_m3;cases(2).x(14)=P.flood.capacity_m3-cases(2).x(13);
cases(2).c.pump_front=1;cases(2).c.pump_rear=1;
cases(4).x(3)=.15;cases(4).x(4:5)=deg2rad([28;-32]);
rows=zeros(4,5);traces=cell(4,4,2);timings=cell(4,1);N=16;dt=.02;
for k=1:numel(cases)
    times=zeros(4,2);state_error=0;load_error=0;
    for rep=1:4
        order=1:2;if any(rep==[2 3]),order=[2 1];end
        for variant=order
            Q=cases(k).P;Q.model.compiled_kernels_enable=variant==2;
            simulate(Q,cases(k).x,cases(k).c,N,dt); % 每次参数切换同等预热，排除编译及启动。
            timer=tic;[X,L]=simulate(Q,cases(k).x,cases(k).c,N,dt);times(rep,variant)=toc(timer);
            traces{k,rep,variant}=struct('state',X,'load',L);
        end
        a=traces{k,rep,1};b=traces{k,rep,2};
        state_error=max(state_error,max(abs(a.state-b.state),[],'all'));
        load_error=max(load_error,max(abs(a.load-b.load),[],'all'));
        assert(state_error<1e-10 && load_error<1e-7,'V14:CompiledTrajectory','Compiled trajectory differs.');
    end
    med=median(times,1);rows(k,:)=[med,med(1)/med(2),state_error,load_error];timings{k}=times;
    fprintf('%s: MATLAB %.4f / compiled %.4f s; %.3fx; errors %.3g / %.3g\n',cases(k).name,rows(k,:));
end
T=array2table(rows,'VariableNames',{'matlab_wall_s','compiled_wall_s','speedup','state_error','wrench_error'});
T=addvars(T,{cases.name}','Before',1,'NewVariableNames','scenario');disp(T);
save(fullfile(root,'output','performance','compiled_paired.mat'),'T','traces','timings','N','dt');
writetable(T,fullfile(root,'output','performance','compiled_paired.csv'));
end
function [X,L]=simulate(P,x,c,N,dt)
X=zeros(numel(x),N);L=zeros(6,N);
for j=1:N
    [x,d]=auv_step(x,c,dt,P,(j-1)*dt);c=d.command;P.transition=d.transition_next;
    X(:,j)=x;L(:,j)=d.total_wrench_b+d.inertial_wrench_b;
end
end
