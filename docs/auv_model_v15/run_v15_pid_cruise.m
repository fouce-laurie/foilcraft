function result = run_v15_pid_cruise(output_dir)
% Reproduce the V15 static-water PID trial and its open-loop comparisons.
root = auv_v15_prepare_paths();
if nargin < 1
    output_dir = fullfile(root,'output','pid_cruise');
end
if ~isfolder(output_dir)
    mkdir(output_dir);
end
P = auv_parameters();
dt = .02;
x = zeros(12,1);
x(3) = 5;
x(5) = -.07;
x(7) = 1.5;
x(9) = x(7)*tan(x(5));
x = auv_flood_initialize(x,P);

% Solve for equal RPM and two symmetric flap angles at the chosen pitch.
options = optimset('Display','off','TolX',1e-8,'TolFun',1e-12);
fit = fminsearch(@(a) trim_cost(a,x,P),[.93,2,-7],options);
trim = struct('command',trim_command(fit),'pitch_rad',x(5));
residual = auv_dynamics_rhs(x,trim.command,P,0);
assert(max(abs(residual(3:end))) < 1e-6,'V15:PIDTrim','Trim residual is too large.');

config.speed_pi = [1800 400]; % rpm per speed error and its integral
config.heading_pd = [60 220]; % deg per rad and rad/s
config.sway_feedback_deg_per_m_s = 115;
config.depth_pd = [.2 .25]; % rad per m and m/s
config.pitch_pd = [180 80]; % deg per rad and rad/s
config.roll_pd = [55 25]; % deg per rad and rad/s
config.roll_rudder_mix = .42;
config.pitch_offset_limit_rad = deg2rad(8);
config.minimum_speed_m_s = 1;
config.rpm_limit = min(P.prop.rpm_max,P.fixed_prop.rpm_max);
config.rudder_limit_deg = rad2deg(P.rudder.delta_limit);
config.flap_limit_deg = P.main_wings.flap.limit_deg-P.main_wings.flap.amplitude_deg;
config.actuator_rate = [800;60;60*ones(4,1)]; % rpm/s or deg/s

% Independent small command changes at the same trim state.
commands = repmat(trim.command,4,1);
commands(1).folding_prop_rpm = commands(1).folding_prop_rpm+100;
commands(1).fixed_prop_rpm = commands(1).fixed_prop_rpm+100;
commands(2).rudder_deg = commands(2).rudder_deg+2;
commands(3).main_flap_deg = commands(3).main_flap_deg+2*[1;1;-1;-1];
commands(4).main_flap_deg = commands(4).main_flap_deg+2*[1;-1;1;-1];
acceleration = zeros(4,6);
for j = 1:numel(commands)
    rate = auv_dynamics_rhs(x,commands(j),P,0);
    acceleration(j,:) = (rate(7:12)-residual(7:12))';
end
channels = ["RPM +100";"rudder +2 deg";"pitch flap +2 deg";"roll flap +2 deg"];
open_loop = [table(channels),array2table(acceleration,'VariableNames', ...
    {'u_dot_m_s2','v_dot_m_s2','w_dot_m_s2','p_dot_rad_s2','q_dot_rad_s2','r_dot_rad_s2'})];

initial = x;
initial(4) = deg2rad(.5);
initial_target = [x(7);0;x(3)];
final_target = [1.65;deg2rad(10);4.5];
step_time = 2;
time = (0:dt:40)';
without_roll = config;
without_roll.roll_pd = [0 0];
without_roll.roll_rudder_mix = 0;
case_names = ["closed_loop";"without_roll";"open_loop"];
case_config = {config,without_roll,[]};
for j = 1:numel(case_names)
    fprintf('Running %s\n',case_names(j));
    runs(j) = simulate_case(initial,initial_target,final_target,step_time,time,trim,case_config{j},P); %#ok<AGROW>
end

summary = summarize(case_names,runs,time,final_target,step_time);
writetable(open_loop,fullfile(output_dir,'open_loop_response.csv'));
writetable(summary,fullfile(output_dir,'summary.csv'));
result = struct('trim',trim,'trim_state',x,'trim_residual',residual, ...
    'config',config,'time_s',time,'step_time_s',step_time, ...
    'case_names',case_names,'runs',runs,'summary',summary,'open_loop',open_loop);
save(fullfile(output_dir,'results.mat'),'result');
plot_results(time,case_names,runs,output_dir);
disp(open_loop);
disp(summary);
end

function cost = trim_cost(a,x,P)
if a(1)<0 || a(1)>min(P.prop.rpm_max,P.fixed_prop.rpm_max)/1000 || ...
        any(abs(a([2 2 3 3])')>P.main_wings.flap.limit_deg-P.main_wings.flap.amplitude_deg)
    cost = 1+sum(a.^2);
    return;
end
rate = auv_dynamics_rhs(x,trim_command(a),P,0);
cost = sum(rate([7 9 11]).^2);
end

function command = trim_command(a)
command = auv_command();
command.mode = 'underwater';
command.folding_prop_rpm = 1000*a(1);
command.fixed_prop_rpm = command.folding_prop_rpm;
command.main_flap_deg = a([2 2 3 3])';
end

function run = simulate_case(x,initial_target,final_target,step_time,time,trim,config,P)
state = zeros(numel(time),numel(x));
targets = repmat(initial_target',numel(time),1);
targets(time>=step_time,:) = repmat(final_target',nnz(time>=step_time),1);
applied = zeros(numel(time)-1,6);
memory = [];
state(1,:) = x';
dt = time(2)-time(1);
for k = 1:numel(time)-1
    command = trim.command;
    if ~isempty(config)
        [command,memory] = auv_pid_cruise_step(x,targets(k,:)',trim,config,memory,dt);
    end
    [x,diagnostics] = auv_step(x,command,dt,P,time(k));
    P.transition = diagnostics.transition_next;
    applied(k,:) = [command.folding_prop_rpm,command.rudder_deg,command.main_flap_deg'];
    state(k+1,:) = x';
end
run = struct('state',state,'targets',targets,'commands',applied);
end

function summary = summarize(names,runs,time,target,step_time)
% Settling requires all three signals to stay inside their bands to the end.
tolerance = [.03,deg2rad(1),.05];
window = time>=time(end)-5;
metrics = nan(numel(names),8);
for j = 1:numel(names)
    state = runs(j).state;
    errors = state(:,[7 6 3])-target';
    errors(:,2) = atan2(sin(errors(:,2)),cos(errors(:,2)));
    after_step = find(time>=step_time);
    last_outside = find(any(abs(errors(after_step,:))>tolerance,2),1,'last');
    if isempty(last_outside)
        metrics(j,5) = 0;
    elseif last_outside < numel(after_step)
        metrics(j,5) = time(after_step(last_outside+1))-step_time;
    end
    errors(:,2) = rad2deg(errors(:,2));
    metrics(j,1:3) = max(abs(errors(window,:)),[],1);
    metrics(j,4) = max(abs(rad2deg(state(:,4))));
    command = runs(j).commands;
    metrics(j,6:8) = [max(command(:,1)),max(abs(command(:,2))),max(abs(command(:,3:6)),[],'all')];
end
summary = [table(names,'VariableNames',{'case_name'}),array2table(metrics,'VariableNames', ...
    {'last_5s_max_speed_error_m_s','last_5s_max_heading_error_deg','last_5s_max_depth_error_m', ...
    'peak_abs_roll_deg','joint_settling_s','peak_rpm','peak_abs_rudder_deg','peak_abs_flap_deg'})];
end

function plot_results(time,names,runs,output_dir)
fig = figure('Visible','off','Color','white','Position',[0 0 1180 690]);
cleanup = onCleanup(@()close(fig)); %#ok<NASGU>
layout = tiledlayout(fig,2,2,'TileSpacing','compact','Padding','compact');
indices = [7 6 3 4];
units = [1 180/pi 1 180/pi];
labels = {'Forward speed (m/s)','Heading (deg)','Depth down (m)','Roll (deg)'};
legend_labels = {'Cruise with roll PD','Cruise without roll PD','Open-loop trim'};
for tile = 1:numel(indices)
    ax = nexttile(layout);
    hold(ax,'on');
    grid(ax,'on');
    for j = 1:numel(names)
        trace = runs(j).state(:,indices(tile))*units(tile);
        plot(ax,time,trace,'LineWidth',1.3,'DisplayName',legend_labels{j});
    end
    if tile<=3
        stairs(ax,time,runs(1).targets(:,tile)*units(tile),'k--','DisplayName','Target');
    end
    if tile==1
        legend(ax,'Location','best');
    end
    xlabel(ax,'Simulation time (s)');
    ylabel(ax,labels{tile});
end
exportgraphics(fig,fullfile(output_dir,'response.png'),'Resolution',165);
end
