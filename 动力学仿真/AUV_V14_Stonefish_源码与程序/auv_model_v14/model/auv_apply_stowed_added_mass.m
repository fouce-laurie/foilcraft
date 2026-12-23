function [MA,parts,wet]=auv_apply_stowed_added_mass(MA,parts,wet,g,P)
% Sheltered rods do not displace a second independent exterior fluid volume.
% Solid rod masses remain in MRB. The legacy numeric leaf ABI is unchanged.
if ~P.transition.stowed_shield_enable,return;end
fractions=auv_mechanism_exposure(g,P);
for k=2:5
 index=1+double(k>=4);parts(:,:,k)=fractions(index)*parts(:,:,k);wet(k)=fractions(index)*wet(k);
end
MA=zeros(6);pairs=[6 7;8 9;10 11];
for j=1:3,MA=MA+(parts(:,:,pairs(j,1))+parts(:,:,pairs(j,2)));end
for j=[1 2 3 4 5 12 13 14],MA=MA+parts(:,:,j);end
MA=(MA+MA')/2;
end
