function state=v14_resolve_full_water_roundoff(state,P)
% Only resolve full-volume tails within 32 representable double intervals.
% Do not use the much wider physical boundary tolerance as a snap distance.
% Air content, physical flow rules, integration step and other states stay as-is.
if strcmp(getenv('V14_DISABLE_ROUNDOFF_SNAP'),'1') || ~P.flood.enable,return;end
capacity=P.flood.capacity_m3;
tolerance=min(P.flood.volume_tolerance_m3,32*eps(capacity));
gap=capacity-state(13);
if gap>=0 && gap<=tolerance,state(13)=capacity;end
end
