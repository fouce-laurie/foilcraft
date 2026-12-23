#pragma once
#include <pango/pangocairo.h>
#include <map>
#include <unordered_map>
#include <list>
#include <memory>
#include <vector>
#include <string>
#include <stdexcept>
#include <limits>
#include <glm/glm.hpp>
// Keep Pango's complete Unicode shaping. Bind/restore GL state once per HUD,
// use one static quad, and upload complete plot lines only when data changes.
class HudText {
 struct Glyph{GLuint texture=0;int width=0,height=0;std::list<std::string>::iterator age;};
 struct Font{cairo_surface_t* surface=nullptr;cairo_t* cr=nullptr;PangoLayout* layout=nullptr;PangoFontDescription* description=nullptr;~Font(){if(layout)g_object_unref(layout);if(description)pango_font_description_free(description);if(cr)cairo_destroy(cr);if(surface)cairo_surface_destroy(surface);}};
 struct Line{GLuint vao=0,vbo=0;size_t count=0;uint64_t revision=std::numeric_limits<uint64_t>::max();};
 std::unordered_map<std::string,Glyph> cache_;std::list<std::string> ages_;std::map<int,std::unique_ptr<Font>> fonts_;std::map<size_t,Line> lines_;
 GLuint program_=0,vao_=0,vbo_=0;int width_=1,height_=1;GLint screen_,origin_,extent_,color_,solid_,image_;
 GLint previous_program_,previous_vao_,previous_buffer_,previous_active_,previous_texture_,unpack_;GLfloat previous_line_width_;
 static GLuint shader(GLenum type,const char* source){GLuint s=glCreateShader(type);glShaderSource(s,1,&source,nullptr);glCompileShader(s);GLint ok;glGetShaderiv(s,GL_COMPILE_STATUS,&ok);if(!ok)throw std::runtime_error("Native HUD text shader failed");return s;}
 static void attributes(){glEnableVertexAttribArray(0);glVertexAttribPointer(0,2,GL_FLOAT,GL_FALSE,4*sizeof(float),nullptr);glEnableVertexAttribArray(1);glVertexAttribPointer(1,2,GL_FLOAT,GL_FALSE,4*sizeof(float),reinterpret_cast<void*>(2*sizeof(float)));}
 void init(){if(program_)return;
  auto v=shader(GL_VERTEX_SHADER,"#version 330 core\nlayout(location=0) in vec2 p;layout(location=1) in vec2 uv;uniform vec2 screen;uniform vec2 origin;uniform vec2 extent;out vec2 tex;void main(){tex=uv;vec2 point=origin+p*extent;gl_Position=vec4(point.x/screen.x*2.-1.,1.-point.y/screen.y*2.,0.,1.);}");
  auto f=shader(GL_FRAGMENT_SHADER,"#version 330 core\nin vec2 tex;uniform sampler2D image;uniform vec4 color;uniform bool solid;out vec4 result;void main(){result=solid?color:vec4(color.rgb,color.a*texture(image,tex).a);}");
  program_=glCreateProgram();glAttachShader(program_,v);glAttachShader(program_,f);glLinkProgram(program_);glDeleteShader(v);glDeleteShader(f);
  screen_=glGetUniformLocation(program_,"screen");origin_=glGetUniformLocation(program_,"origin");extent_=glGetUniformLocation(program_,"extent");color_=glGetUniformLocation(program_,"color");solid_=glGetUniformLocation(program_,"solid");image_=glGetUniformLocation(program_,"image");
  glGenVertexArrays(1,&vao_);glGenBuffers(1,&vbo_);glBindVertexArray(vao_);glBindBuffer(GL_ARRAY_BUFFER,vbo_);
  const float quad[]={0,0,0,0,1,0,1,0,1,1,1,1,0,0,0,0,1,1,1,1,0,1,0,1};glBufferData(GL_ARRAY_BUFFER,sizeof(quad),quad,GL_STATIC_DRAW);attributes();
 }
 Glyph& glyph(const std::string& text,int pixels){std::string key=std::to_string(pixels)+":"+text;auto found=cache_.find(key);if(found!=cache_.end()){ages_.splice(ages_.end(),ages_,found->second.age);return found->second;}
  auto& font=fonts_[pixels];if(!font){font=std::make_unique<Font>();font->surface=cairo_image_surface_create(CAIRO_FORMAT_ARGB32,1,1);font->cr=cairo_create(font->surface);font->layout=pango_cairo_create_layout(font->cr);font->description=pango_font_description_from_string("Noto Sans CJK SC");pango_font_description_set_absolute_size(font->description,pixels*PANGO_SCALE);pango_layout_set_font_description(font->layout,font->description);}
  pango_layout_set_text(font->layout,text.c_str(),-1);int w,h;pango_layout_get_pixel_size(font->layout,&w,&h);w=std::max(1,w);h=std::max(1,h);
  auto* surface=cairo_image_surface_create(CAIRO_FORMAT_ARGB32,w,h);auto* cr=cairo_create(surface);cairo_set_source_rgba(cr,1,1,1,1);pango_cairo_update_layout(cr,font->layout);pango_cairo_show_layout(cr,font->layout);cairo_surface_flush(surface);
  Glyph g;g.width=w;g.height=h;glGenTextures(1,&g.texture);glBindTexture(GL_TEXTURE_2D,g.texture);glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA8,w,h,0,GL_BGRA,GL_UNSIGNED_BYTE,cairo_image_surface_get_data(surface));glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_LINEAR);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_S,GL_CLAMP_TO_EDGE);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_T,GL_CLAMP_TO_EDGE);cairo_destroy(cr);cairo_surface_destroy(surface);
  if(cache_.size()>=1600){auto victim=cache_.find(ages_.front());glDeleteTextures(1,&victim->second.texture);cache_.erase(victim);ages_.pop_front();}
  ages_.push_back(key);g.age=std::prev(ages_.end());return cache_.emplace(key,g).first->second;
 }
 void quad(float x,float y,float w,float h,glm::vec4 color,bool solid){glBindVertexArray(vao_);glUniform2f(origin_,x,y);glUniform2f(extent_,w,h);glUniform4f(color_,color.r,color.g,color.b,color.a);glUniform1i(solid_,solid);glDrawArrays(GL_TRIANGLES,0,6);}
public:
 void begin(int w,int h){width_=w;height_=h;glGetIntegerv(GL_CURRENT_PROGRAM,&previous_program_);glGetIntegerv(GL_VERTEX_ARRAY_BINDING,&previous_vao_);glGetIntegerv(GL_ARRAY_BUFFER_BINDING,&previous_buffer_);glGetIntegerv(GL_ACTIVE_TEXTURE,&previous_active_);glActiveTexture(GL_TEXTURE0);glGetIntegerv(GL_TEXTURE_BINDING_2D,&previous_texture_);glGetIntegerv(GL_UNPACK_ALIGNMENT,&unpack_);glGetFloatv(GL_LINE_WIDTH,&previous_line_width_);glPixelStorei(GL_UNPACK_ALIGNMENT,4);init();glUseProgram(program_);glUniform2f(screen_,width_,height_);glUniform1i(image_,0);}
 void end(){glLineWidth(previous_line_width_);glBindVertexArray(previous_vao_);glBindBuffer(GL_ARRAY_BUFFER,previous_buffer_);glUseProgram(previous_program_);glBindTexture(GL_TEXTURE_2D,previous_texture_);glPixelStorei(GL_UNPACK_ALIGNMENT,unpack_);glActiveTexture(previous_active_);}
 void draw(float x,float y,const std::string& text,glm::vec4 color,int pixels=13){if(text.empty())return;auto& g=glyph(text,pixels);glBindTexture(GL_TEXTURE_2D,g.texture);quad(x,y,g.width,g.height,color,false);}
 void fill(float x,float y,float w,float h,glm::vec4 color){quad(x,y,w,h,color,true);}
 void line(const std::vector<glm::vec2>& points,glm::vec4 color,size_t key,uint64_t revision){if(points.size()<2)return;auto& line=lines_[key];if(!line.vao){glGenVertexArrays(1,&line.vao);glGenBuffers(1,&line.vbo);glBindVertexArray(line.vao);glBindBuffer(GL_ARRAY_BUFFER,line.vbo);attributes();}
  if(line.revision!=revision){std::vector<float> vertices;vertices.reserve(points.size()*4);for(const auto& p:points){vertices.push_back(p.x);vertices.push_back(p.y);vertices.push_back(0);vertices.push_back(0);}glBindBuffer(GL_ARRAY_BUFFER,line.vbo);glBufferData(GL_ARRAY_BUFFER,vertices.size()*sizeof(float),vertices.data(),GL_STATIC_DRAW);line.count=points.size();line.revision=revision;}
  glBindVertexArray(line.vao);glUniform2f(origin_,0,0);glUniform2f(extent_,1,1);glUniform4f(color_,color.r,color.g,color.b,color.a);glUniform1i(solid_,1);glLineWidth(1.5f);glDrawArrays(GL_LINE_STRIP,0,line.count);
 }
 ~HudText(){for(auto& item:cache_)glDeleteTextures(1,&item.second.texture);for(auto& item:lines_){glDeleteBuffers(1,&item.second.vbo);glDeleteVertexArrays(1,&item.second.vao);}if(vbo_)glDeleteBuffers(1,&vbo_);if(vao_)glDeleteVertexArrays(1,&vao_);if(program_)glDeleteProgram(program_);}
};
