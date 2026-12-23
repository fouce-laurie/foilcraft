function app=launch_v14_gui()
root=fileparts(mfilename('fullpath'));addpath(root,'-begin');auv_v14_prepare_paths();
app=auv_maneuvering_gui();
end
