function [V,moment]=auv_lookup_cubic_height(T,pitch,roll,z)
% Preserve monotone volume along height; interpolate body moments separately.
if auv_compiled_kernels_ready('auv_lookup_cubic_v14_mex')
 [V,moment]=auv_lookup_cubic_v14_mex(T.volume_grid,T.moment_body_grid,...
  T.pitch_axis,T.roll_axis,T.height_axis,pitch,roll,z,T.contact_max_body);return;
end
i=min(find(T.pitch_axis<=pitch,1,'last'),numel(T.pitch_axis)-1);
j=min(find(T.roll_axis<=roll,1,'last'),numel(T.roll_axis)-1);
a=(pitch-T.pitch_axis(i))/(T.pitch_axis(i+1)-T.pitch_axis(i));
b=(roll-T.roll_axis(j))/(T.roll_axis(j+1)-T.roll_axis(j));
weights=[(1-a)*(1-b),a*(1-b),(1-a)*b,a*b];ii=[i,i+1,i,i+1];jj=[j,j,j+1,j+1];value=zeros(4,1);
for q=1:4
 v=squeeze(T.volume_grid(ii(q),jj(q),:));m=reshape(T.moment_body_grid(ii(q),jj(q),:,:),[],3);
 % Every angular corner sees the same body-origin depth, rather than the
 % same distance from its pose-dependent lowest mesh vertex.
 h=z+T.contact_max_body(ii(q),jj(q));
 if h<=T.height_axis(1),part=[v(1),m(1,:)];
 elseif h>=T.height_axis(end),part=[v(end),m(end,:)];
 else,part=interp1(T.height_axis,[v,m],h,'pchip');end
 value=value+weights(q)*part';
end
V=value(1);moment=value(2:4);
end
