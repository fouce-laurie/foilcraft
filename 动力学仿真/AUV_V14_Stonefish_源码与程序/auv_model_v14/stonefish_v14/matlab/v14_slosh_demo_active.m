function enabled=v14_slosh_demo_active(P)
enabled=P.cabin_retained.enable && isa(P.cabin_retained.model,'function_handle') && isequal(P.cabin_retained.model,@v14_slosh_coupled_demo);
end
