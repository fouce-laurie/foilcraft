function report=auv_refine_buoyancy_lookup(input_path,output_path)
% Refine height/near-horizontal pitch without enlarging every global axis.
root=fileparts(fileparts(mfilename('fullpath')));
if nargin<1
 input_path=fullfile(root,'data','buoyancy_lookup_expanded.mat');
 if exist(input_path,'file')~=2,input_path=fullfile(root,'data','buoyancy_lookup.mat');end
end
if nargin<2,output_path=fullfile(root,'data','buoyancy_lookup_refined.mat');end
data=load(input_path,'lookup');lookup=data.lookup;P=auv_parameters();
mesh=auv_load_displacement_mesh(P.buoy.mesh_path,P.buoy.mesh_length_scale,P.buoy.body_origin_mesh);
faces=convhulln(mesh.vertices_b);support=mesh.vertices_b(unique(faces(:)),:);
pitch_axes={(-21.5:.5:21.5)',round((-3.5:.1:3.5)',12)};steps=[.01 .005];
lookup.refinements=cell(2,1);started=tic;reports=cell(2,1);
for level=1:2
 pa=pitch_axes{level};ra=lookup.roll_axis;contact=zeros(numel(pa),numel(ra));lowest=contact;
 for i=1:numel(pa)
  N=[-sind(pa(i))*ones(1,numel(ra));cosd(pa(i))*sind(ra');cosd(pa(i))*cosd(ra')];
  heights=support*N;contact(i,:)=max(heights,[],1);lowest(i,:)=min(heights,[],1);
 end
 height_max=ceil(max(contact-lowest,[],'all')/steps(level))*steps(level);
 ha=round((0:steps(level):height_max)',12);shape=[numel(pa),numel(ra),numel(ha)];
 V=zeros(shape);M=zeros([shape,3]);computed=0;clock=tic;
 fprintf('REFINE_LEVEL %d grid=%dx%dx%d max_height=%.3f\n',level,shape,ha(end));
 for i=1:numel(pa)
  if auv_compiled_kernels_ready('auv_slice_grid_v14_mex')
   N=[-sind(pa(i))*ones(1,numel(ra));cosd(pa(i))*sind(ra');cosd(pa(i))*cosd(ra')];
   [v,m]=auv_slice_grid_v14_mex(mesh.a,mesh.b,mesh.c,N,contact(i,:)',lowest(i,:)',ha,...
    mesh.orientation,mesh.full_volume,mesh.full_center_b,mesh.acceleration_token,8);
   V(i,:,:)=reshape(v,[1,numel(ra),numel(ha)]);M(i,:,:,:)=reshape(m,[1,numel(ra),numel(ha),3]);
   computed=computed+nnz(ha'>0 & ha'<contact(i,:)'-lowest(i,:)'+1e-12);
  else
  for j=1:numel(ra)
   n=[-sind(pa(i));cosd(pa(i))*sind(ra(j));cosd(pa(i))*cosd(ra(j))];
   top=contact(i,j);span=top-lowest(i,j);
   for k=2:numel(ha)
    if ha(k)>=span+1e-12
     V(i,j,k)=mesh.full_volume;M(i,j,k,:)=mesh.full_volume*mesh.full_center_b;
    else
     [v,cb,~]=auv_exact_clip_mex(mesh.a,mesh.b,mesh.c,n,ha(k)-top,...
      mesh.orientation,mesh.full_volume,mesh.full_center_b,mesh.acceleration_token);
     V(i,j,k)=v;if v>0,M(i,j,k,:)=v*cb;end;computed=computed+1;
    end
   end
  end
  end
  if mod(i,5)==0 || i==1 || i==numel(pa),fprintf('REFINE_PROGRESS level=%d %d/%d seconds=%.1f\n',level,i,numel(pa),toc(clock));end
 end
 dv=diff(V,1,3);assert(min(dv(:))>=-2e-6 && all(isfinite(M(:))));
 lookup.refinements{level}=struct('pitch_axis',pa,'roll_axis',ra,'height_axis',ha,...
  'volume_grid',V,'moment_body_grid',M,'contact_max_body',contact,...
  'full_volume',mesh.full_volume,'full_center_b',mesh.full_center_b);
 reports{level}=struct('grid_shape',shape,'computed_points',computed,'height_step_m',steps(level),'wall_seconds',toc(clock));
end
lookup.refinement_original_pitch_range=[-20 20];lookup.refinement_original_roll_range=[-20 20];
report=struct('passed',true,'levels',{reports},'wall_seconds',toc(started));lookup.refinement_report=report;
save(output_path,'lookup','-v7.3');fprintf('FULL_POSE_REFINEMENT_DONE seconds=%.1f\n',toc(started));
end
