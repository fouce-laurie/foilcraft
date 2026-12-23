function [command,memory] = auv_pid_cruise_step(state,target,trim,config,memory,dt)
% Static-water forward-cruise controller. State is NED/FRD. Targets are
% [forward speed m/s; heading rad; depth m]. Actuator angles are degrees.
if isempty(memory)
    memory.speed_integral = 0;
    memory.applied = [trim.command.folding_prop_rpm;trim.command.rudder_deg; ...
        trim.command.main_flap_deg];
end

roll = state(4);
pitch = state(5);
heading = state(6);
body_velocity = state(7:9);
body_rate = state(10:12);
speed_error = target(1)-body_velocity(1);
speed_integral = memory.speed_integral+dt*speed_error;
rpm = trim.command.folding_prop_rpm + config.speed_pi*[speed_error;speed_integral];

rudder = trim.command.rudder_deg;
flaps = trim.command.main_flap_deg;
if body_velocity(1) >= config.minimum_speed_m_s
    % Euler angle rates from FRD gyro rates.
    transverse_rate = sin(roll)*body_rate(2)+cos(roll)*body_rate(3);
    pitch_rate = cos(roll)*body_rate(2)-sin(roll)*body_rate(3);
    roll_rate = body_rate(1)+tan(pitch)*transverse_rate;
    heading_rate = transverse_rate/cos(pitch);
    depth_rate = [-sin(pitch),sin(roll)*cos(pitch),cos(roll)*cos(pitch)]*body_velocity;
    heading_error = atan2(sin(target(2)-heading),cos(target(2)-heading));
    % A positive vertical-rudder angle gives negative yaw acceleration.
    rudder = rudder+config.heading_pd*[-heading_error;heading_rate] ...
        -config.sway_feedback_deg_per_m_s*body_velocity(2);
    rudder = limit(rudder,-config.rudder_limit_deg,config.rudder_limit_deg);

    pitch_offset = config.depth_pd*[state(3)-target(3);depth_rate];
    pitch_ref = trim.pitch_rad+limit(pitch_offset,-config.pitch_offset_limit_rad, ...
        config.pitch_offset_limit_rad);
    pitch_flap = config.pitch_pd*[pitch_ref-pitch;-pitch_rate];
    roll_flap = config.roll_pd*[-roll;-roll_rate] - config.roll_rudder_mix*rudder;
    flaps = flaps+pitch_flap*[1;1;-1;-1]+roll_flap*[1;-1;1;-1];
end

requested = [rpm;rudder;flaps];
lower = [0;-config.rudder_limit_deg;-config.flap_limit_deg];
upper = [config.rpm_limit;config.rudder_limit_deg;config.flap_limit_deg];
bounded = limit(requested,lower,upper);
increment = config.actuator_rate*dt;
applied = memory.applied + limit(bounded-memory.applied,-increment,increment);
% Freeze the speed integral when amplitude or slew limiting would wind it up.
if speed_error*(requested(1)-applied(1)) <= 1e-9
    memory.speed_integral = speed_integral;
end
memory.applied = applied;

command = trim.command;
command.folding_prop_rpm = applied(1);
command.fixed_prop_rpm = applied(1);
command.rudder_deg = applied(2);
command.main_flap_deg = applied(3:6);
end

function value = limit(value,lower,upper)
value = min(max(value,lower),upper);
end
