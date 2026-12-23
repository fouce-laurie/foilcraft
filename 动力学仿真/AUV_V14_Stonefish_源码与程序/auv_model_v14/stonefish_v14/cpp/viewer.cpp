// Stonefish renders externally solved V14 states; no second vehicle dynamics.
#include <core/ConsoleSimulationApp.h>
#include <core/GraphicalSimulationApp.h>
#include <core/ScenarioParser.h>
#include <core/SimulationManager.h>
#include <entities/AnimatedEntity.h>
#include <entities/animation/ManualTrajectory.h>
#include <graphics/OpenGLTrackball.h>
#include <graphics/OpenGLPipeline.h>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <vector>
#include <glm/gtx/quaternion.hpp>
#include <chrono>
#include <atomic>
#include <boost/property_tree/xml_parser.hpp>
#include "hud.hpp"
#include "render_reuse.hpp"
class Manager:public sf::SimulationManager {
 std::string scene_,poses_;std::vector<sf::AnimatedEntity*> bodies_;
 std::filesystem::file_time_type pose_stamp_{};
 std::atomic<uint64_t> pose_revision_{0};
 std::atomic<uint64_t> target_revision_{0};
 std::vector<sf::Transform> start_pose_,target_pose_;
 std::vector<int> target_visible_;
 std::chrono::steady_clock::time_point target_at_{};
 double target_time_=0,start_time_=0,display_time_=0,blend_seconds_=0;
 bool blending_=false;
 bool reusable_scene_=false;
public:
 uint64_t pose_revision()const{return pose_revision_.load(std::memory_order_acquire);}
 uint64_t target_revision()const{return target_revision_.load(std::memory_order_acquire);}
 bool reusable_scene()const{return reusable_scene_;}
 Manager(std::string scene,std::string poses):SimulationManager(60.,sf::Solver::SI,sf::CollisionFilter::EXCLUSIVE),scene_(scene),poses_(poses){}
 void BuildScenario() override {
  sf::ScenarioParser parser(this);if(!parser.Parse(scene_))throw std::runtime_error("Scenario parse failed");
  boost::property_tree::ptree scene;boost::property_tree::read_xml(scene_,scene);
  reusable_scene_=scene.get<double>("scenario.environment.ocean.waves.<xmlattr>.height",-1)==0;
  std::ifstream names(std::filesystem::path(scene_).parent_path()/"parts.txt");std::string name;
  while(names>>name){auto* body=dynamic_cast<sf::AnimatedEntity*>(getEntity("v14_"+name));if(!body)throw std::runtime_error("Missing "+name);bodies_.push_back(body);}
  if(bodies_.empty())throw std::runtime_error("No display parts");
  if(sf::SimulationApp::getApp()->hasGraphics()) {
   auto* camera=getTrackball();camera->GlueToMoving(bodies_[0]);
   const glm::vec3 up(0,0,-1),direction=-glm::normalize(glm::vec3(2.5,-3.,-2.2));
   const auto right=glm::normalize(glm::cross(direction,up));
   const glm::mat3 basis(-right,-direction,glm::normalize(glm::cross(right,direction)));
   camera->Rotate(glm::inverse(glm::rotation(up,glm::vec3(0,0,1)))*glm::inverse(glm::quat_cast(basis)));camera->MouseScroll(2.f);
  }
 }
 void SimulationStepCompleted(sf::Scalar) override {
  const auto now=std::chrono::steady_clock::now();
  std::error_code error;const auto stamp=std::filesystem::last_write_time(poses_,error);
  if(!error&&stamp!=pose_stamp_){
  std::ifstream file(poses_);double time;size_t count;
  if(!(file>>time>>count)||count!=bodies_.size())return;
  std::vector<sf::Transform> transforms;std::vector<int> visible;
  for(size_t i=0;i<count;++i){double x,y,z,qx,qy,qz,qw;int render;if(!(file>>x>>y>>z>>qx>>qy>>qz>>qw>>render))return;
   if(!std::isfinite(x+y+z+qx+qy+qz+qw))return;
   sf::Quaternion q(qx,qy,qz,qw);if(q.length2()<1e-12)return;q.normalize();transforms.emplace_back(q,sf::Vector3(x,y,z));visible.push_back(render);}
  const double gap=std::chrono::duration<double>(now-target_at_).count();
  // Only interpolate display transforms between received, solved poses. Never
  // extrapolate the dynamics or modify solver states, diagnostics or history.
  blending_=!target_pose_.empty()&&time>target_time_&&gap<.5&&std::getenv("V14_DISABLE_POSE_SMOOTHING")==nullptr;
  start_pose_.clear();for(auto* body:bodies_)start_pose_.push_back(body->getOTransform());
  start_time_=display_time_;target_time_=time;target_at_=now;blend_seconds_=std::clamp(gap,.02,.2);
  target_pose_=std::move(transforms);target_visible_=std::move(visible);
  pose_stamp_=stamp;
  target_revision_.fetch_add(1,std::memory_order_release);
  }else if(!blending_)return;
  if(target_pose_.empty())return;
  const double alpha=blending_?std::clamp(std::chrono::duration<double>(now-target_at_).count()/blend_seconds_,0.,1.):1.;
  display_time_=alpha==1.?target_time_:start_time_+alpha*(target_time_-start_time_);
  for(size_t i=0;i<bodies_.size();++i){
   const auto& from=start_pose_[i];const auto& to=target_pose_[i];
   const auto displayed=alpha==1.?to:sf::Transform(from.getRotation().slerp(to.getRotation(),alpha),from.getOrigin().lerp(to.getOrigin(),alpha));
   auto* trajectory=dynamic_cast<sf::ManualTrajectory*>(bodies_[i]->getTrajectory());trajectory->setTransform(displayed);trajectory->setLinearVelocity(sf::Vector3(0,0,0));trajectory->setAngularVelocity(sf::Vector3(0,0,0));bodies_[i]->setRenderable(target_visible_[i]!=0);bodies_[i]->Update(0);
  }
  blending_=alpha<1.;
  // Reuse leaves Stonefish's next drawing queue occupied. Replace it here,
  // on the simulation thread that owns the bodies, before publishing the new
  // pose revision. The renderer can then never consume an older pending pose.
  if(sf::SimulationApp::getApp()->hasGraphics()){
   auto* pipeline=static_cast<sf::GraphicalSimulationApp*>(sf::SimulationApp::getApp())->getGLPipeline();
   SDL_LockMutex(pipeline->getDrawingQueueMutex());pipeline->PurgeDrawingQueue();pipeline->PurgeSelectedDrawingQueue();UpdateDrawingQueue();pose_revision_.fetch_add(1,std::memory_order_release);SDL_UnlockMutex(pipeline->getDrawingQueueMutex());
  }else pose_revision_.fetch_add(1,std::memory_order_release);
  std::ofstream applied(poses_+".applied.tmp");applied<<std::setprecision(17)<<display_time_<<" "<<bodies_.size()<<"\n";
  for(auto* body:bodies_){auto t=body->getOTransform();auto p=t.getOrigin();auto q=t.getRotation();applied<<p.x()<<" "<<p.y()<<" "<<p.z()<<" "<<q.x()<<" "<<q.y()<<" "<<q.z()<<" "<<q.w()<<" "<<int(body->isRenderable())<<"\n";}applied.close();std::filesystem::rename(poses_+".applied.tmp",poses_+".applied");
 }
};
class Batch:public sf::ConsoleSimulationApp {
 int steps_=0;
public:using sf::ConsoleSimulationApp::ConsoleSimulationApp;
 void LoopInternal() override {StepSimulation();if(++steps_>=180){StopSimulation();Quit();}}
};
class Display:public sf::GraphicalSimulationApp {
 std::string frame_,camera_;std::chrono::steady_clock::time_point previous_{};long command_=-1;
 V14HUD hud_;
 std::chrono::steady_clock::time_point metrics_at_=std::chrono::steady_clock::now();
 std::vector<double> frame_times_;double consume_total_=0,paint_total_=0,chart_total_=0;unsigned metrics_count_=0;
 uint64_t last_pose_=0,last_target_=0,last_world_=0;bool console_visible_=false;
public:
 Display(const std::string& data,sf::RenderSettings r,sf::HelperSettings h,Manager* m,std::string poses)
  :sf::GraphicalSimulationApp("AUV V14 Stonefish",data,r,h,m),frame_(poses+".ppm"),camera_(poses+".camera"),hud_(std::filesystem::path(poses).parent_path().string()){}
 void KeyDown(SDL_Event* event) override {
  if(event->key.keysym.sym==SDLK_c){console_visible_=!console_visible_;v14::render_reuse.background_needed=console_visible_;v14::render_reuse.background_revision=~uint64_t(0);}
  sf::GraphicalSimulationApp::KeyDown(event);
 }
 void DoHUD() override {
  static bool configured=false;if(!configured){configured=true;if(const char* interval=std::getenv("V14_SWAP_INTERVAL"))SDL_GL_SetSwapInterval(std::atoi(interval));}
  hud_.draw(getGUI(),getWindowWidth(),getWindowHeight());
  std::ifstream input(camera_);long serial;std::string action;double a,b;
  if(input>>serial>>action>>a>>b && serial!=command_){command_=serial;auto* camera=getSimulationManager()->getTrackball();
   if(action=="rotate")camera->Rotate(glm::angleAxis(float(a),glm::vec3(0,0,1))*glm::angleAxis(float(b),glm::vec3(1,0,0)));
   if(action=="zoom")camera->MouseScroll(float(a));v14::render_reuse.invalidate();}
  // Native controls do not need a continuous GPU readback for the old web view.
  const bool capture=std::getenv("V14_CAPTURE_FRAMES")!=nullptr;
  const std::string request=frame_+".request";
  if(!capture&&!std::filesystem::exists(request))return;
  if(!capture)std::filesystem::remove(request);
  const auto now=std::chrono::steady_clock::now();if(now-previous_<std::chrono::milliseconds(200))return;previous_=now;
  int width=getWindowWidth(),height=getWindowHeight();std::vector<unsigned char> pixels(size_t(width)*height*3);
  GLint fbo,buffer,pack;glGetIntegerv(GL_READ_FRAMEBUFFER_BINDING,&fbo);glBindFramebuffer(GL_READ_FRAMEBUFFER,0);glGetIntegerv(GL_READ_BUFFER,&buffer);glGetIntegerv(GL_PACK_ALIGNMENT,&pack);
  glReadBuffer(GL_FRONT);glPixelStorei(GL_PACK_ALIGNMENT,1);glReadPixels(0,0,width,height,GL_RGB,GL_UNSIGNED_BYTE,pixels.data());
  glReadBuffer(buffer);glPixelStorei(GL_PACK_ALIGNMENT,pack);glBindFramebuffer(GL_READ_FRAMEBUFFER,fbo);
  std::ofstream file(frame_+".tmp",std::ios::binary);file<<"P6\n"<<width<<" "<<height<<"\n255\n";
  for(int y=height-1;y>=0;--y)file.write(reinterpret_cast<char*>(pixels.data()+size_t(y)*width*3),width*3);
  file.close();std::filesystem::rename(frame_+".tmp",frame_);
 }
 void LoopInternal() override {
  const auto frame_started=std::chrono::steady_clock::now();
  const auto* manager=static_cast<Manager*>(getSimulationManager());
  auto& cache=v14::render_reuse;cache.pipeline=getGLPipeline();cache.allowed=manager->reusable_scene()&&std::getenv("V14_DISABLE_RENDER_REUSE")==nullptr;
  cache.pose=manager->pose_revision();
  SDL_PumpEvents();SDL_Event event;std::vector<SDL_Event> forwarded;
  while(SDL_PeepEvents(&event,1,SDL_GETEVENT,SDL_FIRSTEVENT,SDL_LASTEVENT)>0)
   if(!hud_.handle_event(event)){
    // Invalidate only camera-affecting input. Window exposure, focus changes,
    // IME composition, key releases and hover only need the cached scene to
    // be presented again; they must not rerender the water while paused.
    const bool drag=event.type==SDL_MOUSEMOTION&&(event.motion.state&(SDL_BUTTON_RMASK|SDL_BUTTON_MMASK));
    const bool camera_key=event.type==SDL_KEYDOWN&&
     (event.key.keysym.sym==SDLK_w||event.key.keysym.sym==SDLK_a||event.key.keysym.sym==SDLK_s||
      event.key.keysym.sym==SDLK_d||event.key.keysym.sym==SDLK_q||event.key.keysym.sym==SDLK_z);
    const bool resized=event.type==SDL_WINDOWEVENT&&
     (event.window.event==SDL_WINDOWEVENT_SIZE_CHANGED||event.window.event==SDL_WINDOWEVENT_RESIZED);
    if(drag||camera_key||resized||event.type==SDL_MOUSEWHEEL||
       event.type==SDL_MOUSEBUTTONDOWN||event.type==SDL_MOUSEBUTTONUP)cache.invalidate();
    forwarded.push_back(event);
   }
  for(auto& pending:forwarded)SDL_PushEvent(&pending);
  sf::GraphicalSimulationApp::LoopInternal();
  const auto now=std::chrono::steady_clock::now();frame_times_.push_back(std::chrono::duration<double,std::milli>(now-frame_started).count());
  consume_total_+=hud_.consume_ms;paint_total_+=hud_.paint_ms;chart_total_+=hud_.chart_ms;++metrics_count_;
  const double elapsed=std::chrono::duration<double>(now-metrics_at_).count();
  if(elapsed>=1&&metrics_count_){auto sorted=frame_times_;std::sort(sorted.begin(),sorted.end());
   const std::string path=std::filesystem::path(frame_).parent_path().string()+"/ui_metrics.json";
   std::ofstream out(path+".tmp");out<<"{\"fps\":"<<metrics_count_/elapsed<<",\"frame_p95_ms\":"<<sorted[std::min(sorted.size()-1,size_t(sorted.size()*.95))]<<",\"gpu_ms\":"<<getDrawingTime()<<",\"swap_interval\":"<<SDL_GL_GetSwapInterval()<<",\"world_renders\":"<<cache.renders<<",\"world_reused\":"<<cache.reused<<",\"background_draws\":"<<cache.backgrounds<<",\"pose_revision\":"<<cache.pose<<",\"rendered_pose_revision\":"<<cache.rendered_pose<<",\"model_pose_updates_hz\":"<<(manager->target_revision()-last_target_)/elapsed<<",\"display_pose_updates_hz\":"<<(cache.pose-last_pose_)/elapsed<<",\"world_renders_hz\":"<<(cache.renders-last_world_)/elapsed<<",\"consume_ms\":"<<consume_total_/metrics_count_<<",\"paint_ms\":"<<paint_total_/metrics_count_<<",\"chart_ms\":"<<chart_total_/metrics_count_<<",\"plot_vertices\":"<<hud_.plotted_points()<<",\"history_count\":"<<hud_.history_size()<<",\"history_hash\":\""<<std::hex<<hud_.history_hash()<<"\"}";out.close();std::filesystem::rename(path+".tmp",path);
   last_pose_=cache.pose;last_target_=manager->target_revision();last_world_=cache.renders;metrics_at_=now;metrics_count_=0;consume_total_=paint_total_=chart_total_=0;frame_times_.clear();
  }
 }
};
int main(int argc,char** argv){try {
 if(argc<3){std::cerr<<"Usage: v14_stonefish scene.scn poses.txt [--headless]\n";return 2;}
 Manager manager(argv[1],argv[2]);std::string data=std::filesystem::path(argv[1]).parent_path().string()+"/";
 if(argc>3 && std::string(argv[3])=="--headless"){Batch app("AUV V14 Stonefish",data,&manager);app.setMaxPhysicsThreads(2);app.Run(true,false,1./60.);}
 else {sf::RenderSettings render;render.windowW=1880;render.windowH=1100;render.verticalSync=true;
 // Four sun-shadow cascades and per-pixel filtering compete with the solver
 // on the shared-memory GPU. Keep lighting, water and full resolution; allow
 // the original display-only shadows as an explicit quality preference.
 const char* shadows=std::getenv("V14_RENDER_SHADOWS");
 render.shadows=shadows&&std::atoi(shadows)!=0?sf::RenderQuality::LOW:sf::RenderQuality::DISABLED;
 render.ao=sf::RenderQuality::DISABLED;render.ssr=sf::RenderQuality::DISABLED;
 sf::HelperSettings helpers;helpers.showFluidDynamics=false;helpers.showCoordSys=false;
 Display app(data,render,helpers,&manager,argv[2]);app.setMaxPhysicsThreads(2);app.Run();}
 return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}}
