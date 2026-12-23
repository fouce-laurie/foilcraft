function T=benchmark_gui_realtime()
% Four sustained GUI runs, with every sample retained; fold case visible.
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();out=fullfile(root,'output','gui_speed_v14');diary(fullfile(out,'gui_sustained.log'));
B=load(fullfile(root,'output','equivalent_optimization_v14','baseline_trajectory.mat'),'cases');pool=gcp('nocreate');if isempty(pool),pool=parpool('Processes',1);end
rows=zeros(4,5);
for k=1:4
 app=launch_v15_gui();if k~=3,app.figure.Visible='off';end
 Q=auv_parameters(B.cases(k).P);app.set_parameters(Q);app.set_state(B.cases(k).x);app.set_command(B.cases(k).c);
 fut=parfeval(pool,@auv_gui_compute_batch,1,app.get_state(),app.get_command(),.02,Q,0,4,['sustained_' num2str(k)]);fetchOutputs(fut);
 before=app.get_time();started=tic;app.start();
 while toc(started)<45,pause(.01);end
 app.pause();wall=toc(started);sim=app.get_time()-before;H=app.get_history();
 assert(numel(H.time)==size(H.state,2) && size(H.model_wrench,2)==numel(H.time));
 assert(max(abs(diff(H.time)-.02))<1e-10);assert(all(isfinite(H.state),'all'));
 rows(k,:)=[sim,wall,sim/wall,numel(H.time),double(k==3)];fprintf('SUSTAINED_GUI %d sim %.4f wall %.4f ratio %.4f samples %d visible %d\n',k,rows(k,:));app.close();pause(.3);drawnow;
end
T=array2table(rows,'VariableNames',{'simulation_s','wall_s','real_time_ratio','samples','visible'});writetable(T,fullfile(out,'gui_sustained.csv'));disp(T);diary off;

end
