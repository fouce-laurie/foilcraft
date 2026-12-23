function report=auv_extend_buoyancy_lookup(output_path,angle_step,height_step)
% Offline exact STL slicing over all gravity directions; preserve old nodes.
% The online model still interpolates volume and body first moment.
root=fileparts(fileparts(mfilename('fullpath')));
if nargin<1,output_path=fullfile(root,'data','buoyancy_lookup_expanded.mat');end
if nargin<2,angle_step=.5;end
if nargin<3,height_step=.05;end
validateattributes(angle_step,{'double'},{'scalar','positive','finite','<=',.5});
validateattributes(height_step,{'double'},{'scalar','positive','finite','<=',.05});
P=auv_parameters();data=load(P.buoy.lookup_path,'lookup');old=data.lookup;
mesh=auv_load_displacement_mesh(P.buoy.mesh_path,P.buoy.mesh_length_scale,P.buoy.body_origin_mesh);
assert(auv_compiled_kernels_ready('auv_exact_clip_mex'),'V14:SliceKernel','Exact STL kernel required.');
assert(abs(mesh.full_volume-old.full_volume)<1e-12 && ...
 norm(mesh.full_center_b-old.full_center_b,Inf)<1e-12,'V14:SliceMesh','Source mesh mismatch.');
pa=unique([(-90:angle_step:90)';old.pitch_axis(:)]);
ra=unique([(-180:angle_step:180)';old.roll_axis(:)]);
% Hull vertices give exact plane extrema; no convex hull replaces the mesh
% used by the actual volume/moment integration.
faces=convhulln(mesh.vertices_b);support=mesh.vertices_b(unique(faces(:)),:);
height_max=ceil(norm(max(support,[],1)-min(support,[],1))/height_step)*height_step;
ha=unique([round((0:height_step:height_max)',12);old.height_axis(:)]);
shape=[numel(pa),numel(ra),numel(ha)];
V=zeros(shape);M=zeros([shape,3]);contact=zeros(shape(1:2));lowest=contact;
[p_shared,pi]=ismember(pa,old.pitch_axis);[r_shared,ri]=ismember(ra,old.roll_axis);
[h_shared,hi]=ismember(ha,old.height_axis);
started=tic;computed=0;reused=0;full=0;empty=0;
fprintf('FULL_POSE_SLICE grid=%dx%dx%d max_height=%.3f triangles=%d\n',shape,ha(end),size(mesh.a,1));
for i=1:shape(1)
 for j=1:shape(2)
  n=[-sind(pa(i));cosd(pa(i))*sind(ra(j));cosd(pa(i))*cosd(ra(j))];
  heights=support(:,1)*n(1)+support(:,2)*n(2)+support(:,3)*n(3);
  top=max(heights);bottom=min(heights);contact(i,j)=top;lowest(i,j)=bottom;
  if p_shared(i) && r_shared(j)
   contact(i,j)=old.contact_max_body(pi(i),ri(j));lowest(i,j)=old.contact_min_body(pi(i),ri(j));
  end
  for k=1:shape(3)
   if p_shared(i) && r_shared(j) && h_shared(k)
    V(i,j,k)=old.volume_grid(pi(i),ri(j),hi(k));
    M(i,j,k,:)=old.moment_body_grid(pi(i),ri(j),hi(k),:);reused=reused+1;
   elseif ha(k)==0
    empty=empty+1;
   elseif ha(k)>=top-bottom+1e-12
    V(i,j,k)=mesh.full_volume;M(i,j,k,:)=mesh.full_volume*mesh.full_center_b;full=full+1;
   else
    [v,cb,~]=auv_exact_clip_mex(mesh.a,mesh.b,mesh.c,n,ha(k)-top,...
     mesh.orientation,mesh.full_volume,mesh.full_center_b,mesh.acceleration_token);
    V(i,j,k)=v;if v>0,M(i,j,k,:)=v*cb;end;computed=computed+1;
   end
  end
 end
 if mod(i,5)==0 || i==1 || i==shape(1)
  fprintf('SLICE_PROGRESS %d/%d elapsed=%.1f s eta=%.1f s computed=%d\n',i,shape(1),toc(started),toc(started)*(shape(1)-i)/i,computed);
 end
end
assert(all(isfinite(V(:))) && all(isfinite(M(:))) && all(V(:)>=0 & V(:)<=mesh.full_volume),...
 'V14:SliceValues','Invalid sliced values.');
dv=diff(V,1,3);assert(min(dv(:))>=-2e-6,'V14:SliceMonotonic','Nonmonotonic STL volume.');
lookup=old;lookup.pitch_axis=pa;lookup.roll_axis=ra;lookup.height_axis=ha;
lookup.volume_grid=V;lookup.moment_body_grid=M;lookup.contact_max_body=contact;lookup.contact_min_body=lowest;
lookup.source_method='original_csv_nodes_plus_exact_STL_BVH_slicing';
lookup.periodic_full_attitude=true;lookup.mesh_revision=mesh.revision;
report=struct('passed',true,'grid_shape',shape,'computed_points',computed,'reused_points',reused,...
 'full_points',full,'empty_points',empty,'wall_seconds',toc(started),'max_volume_decrease_m3',max(0,-min(dv(:))),...
 'angle_step_deg',angle_step,'height_step_m',height_step,'height_max_m',ha(end));
lookup.build_report=report;
save(output_path,'lookup','-v7.3');
fprintf('FULL_POSE_SLICE_DONE seconds=%.3f output=%s\n',toc(started),output_path);
end
