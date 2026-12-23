function fraction=auv_fold_exposure(angle,minimum,maximum,enabled)
% Effective exposed fraction of a mechanism sheltered when stowed.
% End conditions follow the hardware description; intermediate smoothstep
% is an explicit uncalibrated approximation until slot/CAD exposure is known.
if ~enabled,fraction=1;return;end
s=min(max((angle-minimum)/max(maximum-minimum,eps),0),1);
fraction=s*s*(3-2*s);
end
