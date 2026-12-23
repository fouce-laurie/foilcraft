function [MA,parts,wet,radius]=rhs_added(eta,g,P)
[MA,parts,wet]=auv_added_mass_compiled(eta,g,P.added_parameters);
[MA,parts,wet]=auv_apply_stowed_added_mass(MA,parts,wet,g,P);radius=NaN;
end
