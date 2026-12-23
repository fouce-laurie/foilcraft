function benchmark_native()
deploy=fileparts(fileparts(mfilename('fullpath')));addpath(fileparts(deploy));addpath(fullfile(deploy,'compat'),'-begin');auv_v14_prepare_paths();P=auv_parameters();c=auv_command();x=auv_flood_initialize(zeros(12,1),P);x(3)=4;
tic;[Q,e]=auv_prepare_step_parameters(P);fprintf('prepare %g, ready %d, packed %d\n',toc,auv_compiled_kernels_ready('auv_rhs_numeric_v14_mex'),numel(e.rhs_parameters));Q.execution=e;
tic;f=auv_dynamics_rhs(x,c,Q,0);fprintf('derivative %g\n',toc);
tic;[f,d]=auv_dynamics_rhs(x,c,Q,0);fprintf('diagnostics %g\n',toc);
tic;[xn,d]=auv_step(x,c,.02,P,0);fprintf('step %g\n',toc);
end
