function report=test_lookup_kernels()
% Independent MATLAB PCHIP and original exact-slice references.
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
P=auv_parameters();T=auv_load_buoyancy_lookup(P.buoy.lookup_path);rng(199);
grids=[{T};T.refinements(:)];maximum=0;
for level=1:numel(grids)
 G=grids{level};
 for k=1:100
  p=G.pitch_axis(1)+rand*range(G.pitch_axis);r=-180+360*rand;z=-4+8*rand;
  if k<=4,p=G.pitch_axis(1+mod(k,2)*(numel(G.pitch_axis)-1));r=180*(-1)^k;end
  [v,m]=auv_lookup_cubic_height(G,p,r,z);
  i=min(find(G.pitch_axis<=p,1,'last'),numel(G.pitch_axis)-1);
  j=min(find(G.roll_axis<=r,1,'last'),numel(G.roll_axis)-1);corners=zeros(2,2,4);
  for a=1:2
   for b=1:2
    h=min(max(z+G.contact_max_body(i+a-1,j+b-1),G.height_axis(1)),G.height_axis(end));
    values=[reshape(G.volume_grid(i+a-1,j+b-1,:),[],1),reshape(G.moment_body_grid(i+a-1,j+b-1,:,:),[],3)];
    corners(a,b,:)=interp1(G.height_axis,values,h,'pchip');
   end
  end
  ref=zeros(4,1);for a=1:4,ref(a)=interpn(G.pitch_axis(i:i+1),G.roll_axis(j:j+1),corners(:,:,a),p,r,'linear');end
  maximum=max(maximum,max(abs([v;m]-ref)));
 end
end
assert(maximum<1e-12,'V14:PchipKernel','Native PCHIP differs from MATLAB.');
mesh=auv_load_displacement_mesh(P.buoy.mesh_path,P.buoy.mesh_length_scale,P.buoy.body_origin_mesh);
p=[-90,0,90,-70+140*rand(1,17)];r=-180+360*rand(1,numel(p));
N=[-sind(p);cosd(p).*sind(r);cosd(p).*cosd(r)];H=mesh.vertices_b*N;
top=max(H,[],1)';bottom=min(H,[],1)';heights=(0:.2:3.6)';
[V,M]=auv_slice_grid_v14_mex(mesh.a,mesh.b,mesh.c,N,top,bottom,heights,mesh.orientation,mesh.full_volume,mesh.full_center_b,mesh.acceleration_token,8);
slice_error=0;
for j=1:numel(p)
 for k=1:numel(heights)
  if heights(k)==0,v=0;m=zeros(3,1);
  elseif heights(k)>=top(j)-bottom(j)+1e-12,v=mesh.full_volume;m=v*mesh.full_center_b;
  else
   [v,c,~]=auv_exact_clip_mex(mesh.a,mesh.b,mesh.c,N(:,j),heights(k)-top(j),mesh.orientation,mesh.full_volume,mesh.full_center_b,mesh.acceleration_token);
   m=zeros(3,1);if v>0,m=v*c;end
  end
  slice_error=max(slice_error,max(abs([v-V(j,k);m-reshape(M(j,k,:),3,1)])));
 end
end
assert(slice_error<1e-12,'V14:SliceBatch','Batch slicing differs from original exact slicing.');
report=struct('passed',true,'pchip_cases',300,'pchip_maximum_error',maximum,...
 'slice_cases',numel(p)*numel(heights),'slice_maximum_error',slice_error);
save(fullfile(root,'output','lookup_expansion_v14','kernel_checks.mat'),'report');disp(report);
end
