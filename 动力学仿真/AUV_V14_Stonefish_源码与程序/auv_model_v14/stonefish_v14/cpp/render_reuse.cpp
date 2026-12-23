// The Stonefish 1.6 application loop has no virtual render callback. Interpose
// these two public entry points locally in this executable; forward full draws
// to the installed library. No system library, shaders or quality settings change.
#include <graphics/OpenGLPipeline.h>
#include <graphics/IMGUI.h>
#include <dlfcn.h>
#include <stdexcept>
#include <cstdlib>
#include <algorithm>
#include "render_reuse.hpp"

namespace {
template<class Function> Function original(const char* name){
 auto address=dlsym(RTLD_NEXT,name);
 if(!address)throw std::runtime_error("Stonefish 1.6 render entry point unavailable");
 return reinterpret_cast<Function>(address);
}
}
void sf::OpenGLPipeline::Render(sf::SimulationManager* simulation){
 static const auto draw=original<void(*)(sf::OpenGLPipeline*,sf::SimulationManager*)>("_ZN2sf14OpenGLPipeline6RenderEPNS_17SimulationManagerE");
 auto& cache=v14::render_reuse;const auto now=std::chrono::steady_clock::now();
 const bool ours=cache.pipeline==this;
 // Camera/window changes get a short exposure settling period. Between
 // unchanged poses, two maintenance renders per second are sufficient.
 if(ours&&cache.invalid)cache.settle_until=now+std::chrono::seconds(1);
 // Keep HUD/input at the monitor's refresh rate while budgeting expensive
 // water renders separately. Always render explicit camera/window changes.
 static const double scene_hz=[](){const char* value=std::getenv("V14_SCENE_FPS");return value?std::clamp(std::atof(value),15.,120.):60.;}();
 static const int refresh_hz=[](){
  SDL_DisplayMode mode{};auto* window=SDL_GL_GetCurrentWindow();
  return window&&SDL_GetCurrentDisplayMode(SDL_GetWindowDisplayIndex(window),&mode)==0?mode.refresh_rate:0;
 }();
 // Vsync already provides the requested cap on a 60 Hz display. A second
 // timer would reject slightly early refreshes and introduce avoidable gaps.
 const bool refresh_limited=refresh_hz>0&&scene_hz>=refresh_hz&&SDL_GL_GetSwapInterval()>0;
 if(ours&&cache.allowed&&!cache.invalid&&cache.rendered_pose!=cache.pose&&
    !refresh_limited&&now<cache.scene_due){
  ++cache.reused;return;
 }
 const auto refresh=now<cache.settle_until?std::chrono::milliseconds(100):std::chrono::milliseconds(500);
 if(ours&&cache.allowed&&!cache.invalid&&cache.rendered_pose==cache.pose&&now-cache.rendered_at<refresh){
  ++cache.reused;return;
 }
 draw(this,simulation);
 if(ours){
  const auto period=std::chrono::duration_cast<std::chrono::steady_clock::duration>(std::chrono::duration<double>(1./scene_hz));
  // Accumulate deadlines so refresh jitter cannot turn a 60 Hz budget into
  // alternate-frame rendering. Do not accumulate debt after a long idle gap.
  cache.scene_due=cache.invalid||now>=cache.scene_due+period?now+period:cache.scene_due+period;
  cache.invalid=false;cache.rendered_pose=cache.pose;cache.rendered_at=now;++cache.renders;
 }
}
void sf::IMGUI::GenerateBackground(){
 static const auto draw=original<void(*)(sf::IMGUI*)>("_ZN2sf5IMGUI18GenerateBackgroundEv");
 auto& cache=v14::render_reuse;
 // V14 paints its own translucent panels and never samples this blur texture.
 // Keep Stonefish's background available when its native console is visible.
 if(cache.pipeline&&!cache.background_needed)return;
 // The native console can still use the original blurred background. Its
 // source texture is unchanged on reused frames, so the blur is unchanged too.
 if(cache.pipeline&&cache.allowed&&cache.background_revision==cache.renders)return;
 draw(this);
 if(cache.pipeline){cache.background_revision=cache.renders;++cache.backgrounds;}
}
