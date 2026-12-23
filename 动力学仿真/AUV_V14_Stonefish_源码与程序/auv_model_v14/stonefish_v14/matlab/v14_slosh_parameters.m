function P=v14_slosh_parameters(P,enabled)
if ~enabled,P=v14_slosh_base_parameters(P);P=auv_parameters(P);return;end
P.cabin_retained.enable=true;P.cabin_retained.model=@v14_slosh_coupled_demo;
P.cabin_retained.state_count=2;P.cabin_retained.initial_state=zeros(2,1);
P.cabin_retained.model_data=struct('modal_scale',.15,'damping_ratio',.08,'stop_fraction',.12,'wall_frequency_rad_s',18,'wall_damping_ratio',.25);
P.cabin_retained.source='uncalibrated_longitudinal_wall_contact_demo';P=auv_parameters(P);
v14_slosh_config(P);
end
