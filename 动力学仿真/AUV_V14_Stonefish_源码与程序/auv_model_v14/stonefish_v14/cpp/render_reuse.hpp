#pragma once
#include <chrono>
#include <cstdint>

namespace sf {class OpenGLPipeline;}
namespace v14 {
// This bridge owns only manually positioned display bodies and a flat ocean.
// Reuse the previous full-resolution scene between updates; HUD is drawn anew.
// A time limit keeps exposure adaptation and other display effects progressing.
struct RenderReuse {
 sf::OpenGLPipeline* pipeline=nullptr;
 bool allowed=false,invalid=true,background_needed=false;
 uint64_t pose=0,rendered_pose=~uint64_t(0),renders=0,reused=0,backgrounds=0;
 uint64_t background_revision=~uint64_t(0);
 std::chrono::steady_clock::time_point rendered_at{},settle_until{},scene_due{};
 void invalidate(){invalid=true;}
};
inline thread_local RenderReuse render_reuse;
}
