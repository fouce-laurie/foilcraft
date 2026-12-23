function command=auv_rhs_unpack_command(v)
command.fold_front_deg=reshape(v(1:1),[1 1]);
command.fold_rear_deg=reshape(v(2:2),[1 1]);
command.folding_prop_rpm=reshape(v(3:3),[1 1]);
command.rudder_deg=reshape(v(4:4),[1 1]);
command.foil_incidence_deg=reshape(v(5:8),[4 1]);
command.fixed_prop_rpm=reshape(v(9:9),[1 1]);
command.glide_deploy=reshape(v(10:10),[1 1]);
command.glide_rudder_deg=reshape(v(11:11),[1 1]);
command.piston_front_m=reshape(v(12:12),[1 1]);
command.piston_rear_m=reshape(v(13:13),[1 1]);
command.main_flap_deg=reshape(v(14:17),[4 1]);
command.side_wing_rotation_deg=reshape(v(18:19),[2 1]);
command.pump_front=reshape(v(20:20),[1 1]);
command.pump_rear=reshape(v(21:21),[1 1]);
command.pump_front_enable=reshape(v(22:22),[1 1]);
command.pump_rear_enable=reshape(v(23:23),[1 1]);

end
