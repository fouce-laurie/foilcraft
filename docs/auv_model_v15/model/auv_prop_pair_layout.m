function P=auv_prop_pair_layout(P)
% Resolve the switch into the existing physical offset, keeping numeric ABIs.
validateattributes(P.layout.prop_pair_lowered_enable,{'logical','numeric'},{'scalar','binary'});
validateattributes(P.layout.prop_pair_applied_shift_b,{'numeric'},{'real','finite','numel',3});
shift=zeros(3,1);
if P.layout.prop_pair_lowered_enable
 offset=P.fixed_prop.offset_from_folding_b(:);
 validateattributes(offset,{'numeric'},{'real','finite','numel',3});
 assert(norm(offset(1:2))<1e-12 && offset(3)<0,'V14:PropPairLayout',...
  '整体下移要求上推进器位于下推进器正上方。');
 shift(3)=-offset(3);
end
P.geom.prop.offset_rear_tip_b=P.geom.prop.offset_rear_tip_b(:)+...
 (shift-P.layout.prop_pair_applied_shift_b(:));
P.layout.prop_pair_applied_shift_b=shift;
P.layout.prop_pair_lowered_enable=logical(P.layout.prop_pair_lowered_enable);
end
