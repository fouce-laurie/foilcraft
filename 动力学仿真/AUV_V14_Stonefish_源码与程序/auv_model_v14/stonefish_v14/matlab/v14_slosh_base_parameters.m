function Q=v14_slosh_base_parameters(P)
Q=P;Q.cabin_retained.enable=false;Q.cabin_retained.model=[];Q.cabin_retained.state_count=0;Q.cabin_retained.initial_state=zeros(0,1);Q.cabin_retained.model_data=[];
if isfield(Q,'evaluation'),Q=rmfield(Q,'evaluation');end
if isfield(Q,'execution'),Q=rmfield(Q,'execution');end
end
