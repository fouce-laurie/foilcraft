function report=test_gui_browser_gestures()
% Exercise the browser's real drag/commit path, not direct callback invocation.
root=fileparts(fileparts(mfilename('fullpath')));addpath(root);auv_v15_prepare_paths();
app=launch_v15_gui();cleanup=onCleanup(@()app.close()); %#ok<NASGU>
P=app.get_parameters();x=auv_flood_initialize(zeros(12,1),P);x(13)=0;x(14)=P.flood.capacity_m3;app.set_state(x);
c=auv_command();c.fixed_prop_rpm=1738;c.folding_prop_rpm=1738;app.set_command(c);app.start();
started=tic;while app.get_time()<.3 && toc(started)<90,pause(.01);end;assert(app.get_time()>=.3);
tc=matlab.uitest.TestCase.forInteractiveUse;tags={'flap_1','flap_2','flap_3','flap_4','side_wing_1','side_wing_2'};
callbacks=0;
for round=1:2
 for k=1:numel(tags)
  s=findall(app.figure,'Tag',[tags{k} '_slider']);
  % Keep the entire thumb well inside the viewport. Merely scrolling to the
  % component can leave it clipped against the fixed buttons; browser gesture
  % coordinates must also settle after scrolling before the test presses.
  rows=cell2mat(s.Parent.RowHeight);top=max(0,s.Layout.Row-3);
  scroll(s.Parent,0,-sum(rows(1:top))-top*s.Parent.RowSpacing);drawnow;pause(.35);
  target=2*(-1)^round;fprintf('BROWSER_DRAG %d %s %.2f t %.3f\n',round,tags{k},target,app.get_time());
  tc.drag(s,s.Value,target);pause(.05);c=app.get_command();callbacks=callbacks+1;
  if k<=4,value=c.main_flap_deg(k);else,value=c.side_wing_rotation_deg(k-4);end
  fprintf('BROWSER_VALUE command %.12g slider %.12g target %.12g\n',value,s.Value,target);
  if abs(value-target)>=.3
   H=app.get_history();save(fullfile(root,'output','gui_live_edit_crash_v14','browser_failed_state.mat'),'H','c','k','value','target');
   exportapp(app.figure,fullfile(root,'output','gui_live_edit_crash_v14','browser_failed.png'));
  end
  assert(abs(value-target)<.3,'V14:BrowserDrag','Native drag was lost or reset (command %.9g, slider %.9g, target %.9g).',value,s.Value,target);
  assert(isvalid(app.figure) && strcmp(app.timer.Running,'on'),'V14:BrowserDrag','GUI stopped during a browser gesture.');
 end
end
before=app.get_time();started=tic;while app.get_time()<before+.3 && toc(started)<5,pause(.01);end;assert(app.get_time()>=before+.3);app.pause();
report=struct('passed',true,'native_browser_drags',callbacks,'all_edit_types_applied',true,'simulation_continued',true);disp(report);
save(fullfile(root,'output','gui_live_edit_crash_v14','browser_gesture_checks.mat'),'report');
end
