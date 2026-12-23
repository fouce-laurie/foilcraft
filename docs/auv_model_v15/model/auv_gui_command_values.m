function result=auv_gui_command_values(action,input)
% A fresh numeric snapshot at the GUI/process boundary, independent of widgets.
if strcmp(action,'pack')
 c=input;
 result=[c.fold_front_deg;c.fold_rear_deg;c.folding_prop_rpm;c.rudder_deg;...
  c.foil_incidence_deg(:);c.fixed_prop_rpm;c.glide_deploy;c.glide_rudder_deg;...
  c.piston_front_m;c.piston_rear_m;c.main_flap_deg(:);c.side_wing_rotation_deg(:);...
  c.pump_front;c.pump_rear;c.pump_front_enable;c.pump_rear_enable;double(strcmp(c.mode,'underwater'))];
else
 validateattributes(input,{'double'},{'real','finite','numel',24});v=input(:);c=auv_command();
 c.fold_front_deg=v(1);c.fold_rear_deg=v(2);c.folding_prop_rpm=v(3);c.rudder_deg=v(4);
 c.foil_incidence_deg=v(5:8);c.fixed_prop_rpm=v(9);c.glide_deploy=v(10);c.glide_rudder_deg=v(11);
 c.piston_front_m=v(12);c.piston_rear_m=v(13);c.main_flap_deg=v(14:17);c.side_wing_rotation_deg=v(18:19);
 c.pump_front=v(20);c.pump_rear=v(21);c.pump_front_enable=v(22);c.pump_rear_enable=v(23);
 if v(24)~=0,c.mode='underwater';end
 result=auv_command(c);
end
end
