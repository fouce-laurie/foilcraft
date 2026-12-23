function app=launch_v15_gui()
root=fileparts(mfilename('fullpath'));addpath(root,'-begin');auv_v15_prepare_paths();
app=auv_maneuvering_gui();
end
