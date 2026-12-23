#pragma once
#include <graphics/IMGUI.h>
#include "numeric_edit.hpp"
#include "native_client.hpp"
#include "hud_text.hpp"
#include "plot_history.hpp"
#include <array>
#include <set>
#include <iomanip>
#include <limits>
#include <cctype>
class V14HUD {
 using Tree=V14Tree;NativeClient client_;HudText text_;std::shared_ptr<const Tree> packet_shared_;std::deque<V14HistorySample> history_;V14PlotHistory plot_history_;
 uint64_t history_revision_=0,plot_generation_=0,history_hash_=14695981039346656037ULL;
 const Tree& packet()const{static const Tree empty;return packet_shared_?*packet_shared_:empty;}
 std::array<double,18> controls_{};std::array<double,13> initial_{};double sample_=.02;
 bool connected_=false,dirty_=false,pending_apply_=false;Tree resume_;int monitor_page_=0,plot_page_=0,control_page_=0,table_scroll_=0;
 long revision_=-1,focus_=-1,client_generation_=-1;std::string notice_,results_;NumericEdit editor_;
 struct Rect{float x,y,w,h;bool contains(float a,float b)const{return a>=x&&a<x+w&&b>=y&&b<y+h;}};
 struct Field{int id;Rect box;double* target;double low,high;bool control;};
 struct Button{int id;Rect box;};struct Slider{int id;Rect box;double* target;double low,high;bool control;};
 std::vector<Field> fields_;std::vector<Button> buttons_;std::vector<Slider> sliders_;std::set<int> clicks_;
 int pressed_button_=-1,drag_slider_=-1;float pointer_x_=-1,pointer_y_=-1;std::string keypad_text_;int drawing_height_=1100,drawing_width_=1880;
 glm::vec4 cyan_{.0f,.28f,.37f,1},muted_{.27f,.36f,.40f,1},orange_{.70f,.22f,.08f,1};
 static sf::Uid uid(int item){sf::Uid id;id.owner=140;id.item=item;return id;}
 static std::string number(double v,int digits=3){if(!std::isfinite(v))return "—";std::ostringstream s;s<<std::fixed<<std::setprecision(digits)<<(std::abs(v)<.5*std::pow(10.,-digits)?0:v);return s.str();}
 static const Tree& child(const Tree& p,const std::string& name){static const Tree empty;auto c=p.get_child_optional(name);return c?*c:empty;}
 static double value(const Tree& p,const std::string& name,double fallback=0){return p.get<double>(name,fallback);}
 static double element(const Tree& p,size_t i){size_t n=0;for(const auto& x:p)if(n++==i)return x.second.get_value<double>(std::numeric_limits<double>::quiet_NaN());return 0;}
 static std::string cell(const Tree& p){if(p.empty()){auto s=p.get_value<std::string>();if(s=="null")return "—";if(!s.empty()&&(std::isdigit(static_cast<unsigned char>(s[0]))||std::isspace(static_cast<unsigned char>(s[0]))||s[0]=='-'||s[0]=='+'||s[0]=='.'))try{size_t used;double v=std::stod(s,&used);if(used==s.size())return number(v);}catch(...){}return s;}return "";}
 static std::string command_json(const std::array<double,18>& c){std::ostringstream o;o<<std::setprecision(17)<<"{\"fold_front_deg\":"<<c[0]<<",\"fold_rear_deg\":"<<c[1]<<",\"folding_prop_rpm\":"<<c[2]<<",\"fixed_prop_rpm\":"<<c[3]<<",\"rudder_deg\":"<<c[4]<<",\"piston_front_m\":"<<c[5]<<",\"piston_rear_m\":"<<c[6]<<",\"glide_rudder_deg\":"<<c[7]<<",\"main_flap_deg\":["<<c[8]<<","<<c[9]<<","<<c[10]<<","<<c[11]<<"],\"pump_front\":"<<c[12]<<",\"pump_rear\":"<<c[13]<<",\"side_wing_rotation_deg\":["<<c[14]<<","<<c[15]<<"],\"pump_front_enable\":"<<c[16]<<",\"pump_rear_enable\":"<<c[17]<<"}";return o.str();}
 static std::array<double,18> read_controls(const Tree& p){std::array<double,18> c{};const char* fields[]={"fold_front_deg","fold_rear_deg","folding_prop_rpm","fixed_prop_rpm","rudder_deg","piston_front_m","piston_rear_m","glide_rudder_deg"};for(int i=0;i<8;++i)c[i]=value(p,fields[i]);for(int i=0;i<4;++i)c[8+i]=element(child(p,"main_flap_deg"),i);c[12]=value(p,"pump_front");c[13]=value(p,"pump_rear");for(int i=0;i<2;++i)c[14+i]=element(child(p,"side_wing_rotation_deg"),i);c[16]=value(p,"pump_front_enable");c[17]=value(p,"pump_rear_enable");return c;}
 void consume(){std::shared_ptr<const Tree> published;std::vector<V14HistorySample> delta;bool reset=false;
  if(!client_.snapshot(published,delta,reset,notice_,client_generation_))return;
  if(reset){history_.clear();plot_history_.clear();history_hash_=14695981039346656037ULL;++history_revision_;}
  if(!delta.empty()){for(const auto& sample:delta){sample.hash_into(history_hash_);plot_history_.append(sample);}history_.insert(history_.end(),std::make_move_iterator(delta.begin()),std::make_move_iterator(delta.end()));++history_revision_;}
  if(!published||!published->get_child_optional("command"))return;const Tree& p=*published;
  if(!connected_&&!resume_.empty()){monitor_page_=resume_.get<int>("monitor_page",0);plot_page_=resume_.get<int>("plot_page",0);control_page_=resume_.get<int>("control_page",0);if(resume_.get<bool>("dirty",false)){controls_=read_controls(child(resume_,"controls"));sample_=resume_.get<double>("sample",value(p,"dt",.02));dirty_=true;}}
  auto c=read_controls(child(p,"command"));if(pending_apply_){bool match=true;for(size_t i=0;i<c.size();++i)match&=std::abs(c[i]-controls_[i])<1e-9;if(match&&std::abs(value(p,"dt")-sample_)<1e-10){dirty_=false;pending_apply_=false;}}
  if(!dirty_&&!editor_.active()){controls_=c;sample_=value(p,"dt",.02);}
  if(!connected_)for(size_t i=0;i<13;++i)initial_[i]=element(child(p,"initial"),i);
  long focus=p.get<long>("focus_revision",0);if(focus_>=0&&focus!=focus_){if(auto* window=SDL_GetWindowFromID(1))SDL_RaiseWindow(window);}focus_=focus;
  const bool resume_input=!connected_&&dirty_;
  packet_shared_=std::move(published);connected_=true;revision_=packet().get<long>("revision",0);
  if(resume_input)send_controls();
 }
 void changed(int id=-1){if(packet().get<bool>("dashboard.fold_synchronized",true)){if(id==100)controls_[1]=controls_[0];if(id==110)controls_[0]=controls_[1];}send_controls();}
 void label(sf::IMGUI*,float x,float y,const std::string& s,glm::vec4 color=glm::vec4(-1.f),float scale=1.f){if(color.x<0)color=glm::vec4(.06,.10,.14,1);text_.draw(x,y,s,color,std::max(11,int(std::round(12*scale))));}
    void rectangle(float x,float y,float width,float height,glm::vec4 color) {text_.fill(x,y,width,height,color);}
    bool button(sf::IMGUI* g,int id,float x,float y,float w,float h,const std::string& title) {
        const Rect box{x,y,w,h};buttons_.push_back({id,box});
        const bool hover=box.contains(pointer_x_,pointer_y_);
        rectangle(x,y,w,h,pressed_button_==id?glm::vec4(.28,.46,.55,1):hover?glm::vec4(.57,.69,.74,1):glm::vec4(.48,.59,.64,1));
        label(g,x+std::max(3.f,(w-float(title.size())*5.7f)/2),y+(h-11)/2,title);
        return clicks_.erase(id)>0;
    }
    void begin_edit(const Field& field) {
        editor_.begin(field.id,*field.target,field.low,field.high,field.control);
        if(!SDL_IsTextInputActive())SDL_StartTextInput();
        SDL_Rect rect{int(field.box.x),int(field.box.y),int(field.box.w),int(field.box.h)};SDL_SetTextInputRect(&rect);
    }
    bool commit_edit() {
        const int edited=editor_.id;bool modified=false;const bool ok=editor_.commit(modified);
        // Stopping SDL text input flushes queued TEXTINPUT events. Keep it
        // enabled when changing fields so fast Tab+typing cannot lose a digit.
        if(modified)changed(edited);return ok;
    }
    void row(sf::IMGUI* g,float x,float& y,float width,int id,double& value,double lo,double hi,const std::string& title,unsigned int decimals=1,bool control=true,float height=36) {
        const float numeric_width=width<220?72:96;
        const Rect box{x+width-numeric_width-2,y,numeric_width,20};fields_.push_back({id,box,&value,lo,hi,control});
        label(g,x,y+3,title);
        const bool editing=editor_.id==id;
        rectangle(box.x,box.y,box.w,box.h,editing?glm::vec4(.12,.31,.40,1):glm::vec4(.89,.94,.95,1));
        if(editing && editor_.selected())rectangle(box.x+3,box.y+2,box.w-6,box.h-4,glm::vec4(.20,.47,.62,1));
        label(g,box.x+5,box.y+4,editing?editor_.display():number(value,decimals),editing?glm::vec4(1):glm::vec4(.02,.20,.27,1));
        const float rail_width=width-62;
        sliders_.push_back({id,{x,y+23,rail_width,11},&value,lo,hi,control});
        rectangle(x,y+27,rail_width,4,glm::vec4(.64,.70,.71,1));
        const float fill=float(std::clamp((value-lo)/(hi-lo),0.,1.))*rail_width;
        rectangle(x,y+27,fill,4,glm::vec4(.06,.70,.76,1));rectangle(x+std::clamp(fill-2,0.f,rail_width-4),y+24,4,10,glm::vec4(.95,.98,.98,1));
        double candidate=value;const double step=std::pow(10.,-int(decimals));
        if(button(g,id+1,x+width-54,y+22,24,13,"-"))candidate=std::max(lo,value-step);
        if(button(g,id+2,x+width-27,y+22,24,13,"+"))candidate=std::min(hi,value+step);
        if(candidate!=value){value=candidate;if(control)changed(id);}y+=height;
    }

public:
    bool handle_event(const SDL_Event& event) {
        if(event.type==SDL_MOUSEWHEEL){int x,y;SDL_GetMouseState(&x,&y);if(x>drawing_width_-610&&y>300){table_scroll_=std::clamp(table_scroll_-event.wheel.y*2,0,22);return true;}if(x<610||y>drawing_height_-257)return true;}

        if(event.type==SDL_MOUSEMOTION) {
            pointer_x_=event.motion.x;pointer_y_=event.motion.y;
            if(drag_slider_>=0) {
                for(const auto& slider:sliders_)if(slider.id==drag_slider_) {
                    double v=slider.low+std::clamp((pointer_x_-slider.box.x)/slider.box.w,0.f,1.f)*(slider.high-slider.low);
                    if(slider.id==260 || slider.id==270)v=std::round(v);
                    if(*slider.target!=v){*slider.target=v;if(slider.control)changed(slider.id);}
                }
                return true;
            }
        }
        if(event.type==SDL_MOUSEBUTTONDOWN && event.button.button==SDL_BUTTON_LEFT) {
            pointer_x_=event.button.x;pointer_y_=event.button.y;
            for(const auto& field:fields_)if(field.box.contains(pointer_x_,pointer_y_)) {
                if(editor_.id==field.id) return true;
                if(!commit_edit())return true;
                begin_edit(field);return true;
            }
            for(const auto& button:buttons_)if((button.id==1 || button.id==6) && button.box.contains(pointer_x_,pointer_y_)) {
                if(button.id==6)editor_.cancel();
                pressed_button_=button.id;return true;
            }
            const bool had_edit=editor_.active();
            if(!commit_edit())return true;
            for(const auto& slider:sliders_)if(slider.box.contains(pointer_x_,pointer_y_)) {
                drag_slider_=slider.id;
                double v=slider.low+std::clamp((pointer_x_-slider.box.x)/slider.box.w,0.f,1.f)*(slider.high-slider.low);
                if(slider.id==260 || slider.id==270)v=std::round(v);
                    if(*slider.target!=v){*slider.target=v;if(slider.control)changed(slider.id);}
                return true;
            }
            for(const auto& button:buttons_)if(button.box.contains(pointer_x_,pointer_y_)) {pressed_button_=button.id;return true;}
            if(had_edit)return true;
        }
        if(event.type==SDL_MOUSEBUTTONUP && event.button.button==SDL_BUTTON_LEFT) {
            if(drag_slider_>=0){drag_slider_=-1;return true;}
            if(pressed_button_>=0) {
                for(const auto& button:buttons_)if(button.id==pressed_button_ && button.box.contains(event.button.x,event.button.y))clicks_.insert(button.id);
                pressed_button_=-1;return true;
            }
        }
        if(event.type==SDL_WINDOWEVENT && event.window.event==SDL_WINDOWEVENT_FOCUS_LOST) {
            // Keep the draft for returning to the window; do not leak a drag.
            drag_slider_=pressed_button_=-1;
        }
        if(event.type==SDL_TEXTINPUT && editor_.active()) {
            const std::string text=event.text.text;
            if(keypad_text_!=text && !(keypad_text_=="." && text==","))editor_.insert(text);
            keypad_text_.clear();return true;
        }
        if(event.type==SDL_TEXTEDITING && editor_.active())return true;
        if(event.type==SDL_KEYDOWN && editor_.active()) {
            const auto key=event.key.keysym.sym;
            keypad_text_.clear();
            const auto scan=event.key.keysym.scancode;
            if(scan>=SDL_SCANCODE_KP_1 && scan<=SDL_SCANCODE_KP_9)keypad_text_=char('1'+scan-SDL_SCANCODE_KP_1);
            else if(scan==SDL_SCANCODE_KP_0)keypad_text_="0";
            else if(scan==SDL_SCANCODE_KP_PERIOD || scan==SDL_SCANCODE_KP_COMMA)keypad_text_=".";
            else if(scan==SDL_SCANCODE_KP_MINUS)keypad_text_="-";
            else if(scan==SDL_SCANCODE_KP_PLUS)keypad_text_="+";
            if(!keypad_text_.empty()){editor_.insert(keypad_text_);return true;}
            if(key==SDLK_ESCAPE){editor_.cancel();return true;}
            if(key==SDLK_RETURN || key==SDLK_KP_ENTER){commit_edit();return true;}
            if(key==SDLK_TAB) {
                const int current=editor_.id;
                if(!commit_edit())return true;
                for(size_t i=0;i<fields_.size();++i)if(fields_[i].id==current) {
                    const int step=(event.key.keysym.mod&KMOD_SHIFT)?-1:1;
                    begin_edit(fields_[(i+fields_.size()+step)%fields_.size()]);break;
                }
                return true;
            }
            editor_.key(key,SDL_Keymod(event.key.keysym.mod));return true;
        }
        if(event.type==SDL_KEYUP && editor_.active())return true;
        return false;
    }

    explicit V14HUD(const std::string& results):client_(results),results_(results){try{boost::property_tree::read_json(results+"/native_hud_state.json",resume_);}catch(...){} }
    void send_controls(){std::ostringstream out;out<<std::setprecision(17)<<"{\"action\":\"command\",\"command\":"<<command_json(controls_)<<",\"dt\":"<<sample_<<"}";client_.send_controls(out.str());dirty_=pending_apply_=true;}
    void action(const std::string& name){if(name!="pause"&&!commit_edit())return;client_.send("{\"action\":\""+name+"\"}");}
    void apply_initial(){if(!commit_edit())return;std::ostringstream out;out<<std::setprecision(17)<<"{\"action\":\"initial\",\"state\":[";for(size_t i=0;i<initial_.size();++i){if(i)out<<',';out<<initial_[i];}out<<"]}";client_.send(out.str());}
private:
    void panel(float x,float y,float w,float h){text_.fill(x,y,w,h,glm::vec4(.94,.96,.97,.86));rectangle(x,y,w,2,glm::vec4(.08,.46,.53,1));}
    void table(sf::IMGUI* g,float x,float& y,float w,const Tree& rows,const std::vector<std::string>& headers,const std::vector<float>& widths,float row_h=23,int offset=0,int max_rows=100){
      offset=std::clamp(offset,0,std::max(0,int(rows.size())-max_rows));float at=x;for(size_t j=0;j<headers.size();++j){label(g,at+5,y,headers[j],cyan_,.95);at+=widths[j]*w;}y+=24;int i=0,drawn=0;
      for(const auto& row:rows){if(i++<offset)continue;if(drawn>=max_rows)break;if(drawn%2==0)rectangle(x,y,w,row_h,glm::vec4(.88,.92,.94,1));at=x;size_t j=0;for(const auto& c:row.second){if(j>=widths.size())break;label(g,at+5,y+3,cell(c.second),glm::vec4(-1.f),.93);at+=widths[j++]*w;}y+=row_h;++drawn;}
    }
    void monitor(sf::IMGUI* g,float x,float y,float w,float bottom){panel(x,y,w,bottom-y);label(g,x+12,y+8,"整艇实时监测 · 六自由度总载荷（含惯性项）",cyan_,1.1);y+=37;
      table(g,x+10,y,w-20,child(packet(),"dashboard.six_dof"),{"自由度","力 / 力矩","单位","瞬时加速度","单位"},{.19,.24,.12,.26,.19},22);
      label(g,x+12,y+5,"艇体系 X 前 / Y 右 / Z 下；K 横滚 / M 俯仰 / N 偏航",muted_,.94);y+=32;
      const char* pages[]={"运动状态","受力分解","重心与浮力","推进与水翼","构型与边界","舱水与双泵"};
      for(int i=0;i<6;++i)if(button(g,30+i,x+10+(i%3)*(w-20)/3,y+(i/3)*31,(w-26)/3,26,(i==monitor_page_?"● ":"")+std::string(pages[i]))){monitor_page_=i;table_scroll_=0;}
      y+=65;const char* extra_pages[]={"X向晃荡/撞壁","垂向正弦扰动"};for(int i=0;i<2;++i)if(button(g,36+i,x+10+i*(w-20)/2,y,(w-26)/2,26,(monitor_page_==6+i?"● ":"")+std::string(extra_pages[i]))){monitor_page_=6+i;table_scroll_=0;}y+=36;float inner=w-24,left=x+12;int capacity=std::max(1,int((bottom-y-38)/22));
      if(!connected_){label(g,left,y,"正在读取 V14 模型数据…",muted_);return;}
      if(monitor_page_==0){table(g,left,y,inner,child(packet(),"dashboard.motion"),{"状态量","数值","单位"},{.46,.34,.20});y+=12;table(g,left,y,inner,child(packet(),"dashboard.velocity"),{"速度量","数值","单位"},{.46,.34,.20});}
      if(monitor_page_==1){table(g,left,y,inner,child(packet(),"dashboard.forces"),{"受力来源","Fx [N]","Fy [N]","Fz [N]","K [N·m]","M [N·m]","N [N·m]"},{.34,.11,.11,.11,.11,.11,.11},22,table_scroll_,capacity);label(g,left,bottom-30,"方程残差：力 "+scientific(element(child(packet(),"dashboard.residual"),0))+" N；力矩 "+scientific(element(child(packet(),"dashboard.residual"),1))+" N·m",muted_,.95);}
      if(monitor_page_==2){table(g,left,y,inner,child(packet(),"dashboard.centers"),{"艇体系位置 [m]","X","Y","Z"},{.43,.19,.19,.19},22);y+=12;table(g,left,y,inner,child(packet(),"dashboard.buoyancy"),{"质量 / 浸没 / 静水","数值","单位"},{.59,.27,.14},22,table_scroll_,std::max(1,int((bottom-y-20)/22)));}
      if(monitor_page_==3){table(g,left,y,inner,child(packet(),"dashboard.propellers"),{"尾推","rpm","推力 N","反扭矩 N·m","桨盘浸水 %","推力保留 %"},{.12,.13,.18,.19,.19,.19},27);y+=24;table(g,left,y,inner,child(packet(),"dashboard.foils"),{"水翼","设定角 °","有效攻角 °","升力 N","阻力 N","浸没 %"},{.26,.14,.18,.15,.15,.12},31);label(g,left,y+18,"主翼设定角为固定安装角；襟翼指令见左侧操纵区。",muted_,.96);label(g,left,y+44,"四翼局部升力 "+number(element(child(packet(),"dashboard.wing_support"),0))+" N；竖直向上合力 "+number(element(child(packet(),"dashboard.wing_support"),1))+" N",cyan_);}
      if(monitor_page_==4)table(g,left,y,inner,child(packet(),"dashboard.configuration"),{"构型 / 边界","数值","单位"},{.62,.24,.14},22,table_scroll_,capacity);
      if(monitor_page_==5){label(g,left,y,"双泵喷流合计惯性系向上 "+number(value(packet(),"dashboard.pump_up"))+" N",cyan_);y+=26;table(g,left,y,inner,child(packet(),"dashboard.water"),{"舱水 / 通气 / 双泵","数值 / 状态","单位"},{.53,.32,.15},22,table_scroll_,std::max(1,int((bottom-y-24)/22)));}
      if(monitor_page_==6){
       const bool enabled=packet().get<bool>("slosh.enabled",false),active=packet().get<bool>("slosh.active",false);
       label(g,left,y,enabled?(active?"已启用 · 仅X向相对运动与艇体耦合":"已启用 · 当前空舱/满舱，无自由液面晃荡"):"演示未启用；左侧可启用或选择“半舱观察”",cyan_);y+=25;
       label(g,left,y,"未标定：弹簧/阻尼接触演示，不代表实艇冲击预测。",orange_,.95);y+=30;
       const auto& info=child(packet(),"slosh");
       for(int axis=0;axis<1;++axis){double q=element(child(info,"position_m"),axis),v=element(child(info,"velocity_m_s"),axis),limit=element(child(info,"travel_m"),axis),wall=element(child(info,"wall_force_N"),axis);
        label(g,left,y,std::string(axis?"横向 Y":"纵向 X")+"：位移 "+number(q*1000,2)+" mm；速度 "+number(v,3)+" m/s",cyan_);y+=25;
        const float rail=inner-70;rectangle(left+30,y,rail,34,glm::vec4(.65,.79,.84,1));rectangle(left+30,y,3,34,cyan_);rectangle(left+27+rail,y,3,34,cyan_);
        const float at=left+30+rail*(.5+.46*std::clamp(q/std::max(limit,1e-8),-1.,1.));rectangle(at-4,y+4,8,26,std::abs(wall)>1e-6?orange_:glm::vec4(.02,.43,.66,1));y+=42;
        label(g,left,y,"等效坐标示意；壁面反力 "+number(wall,2)+" N；频率 "+number(element(child(info,"frequency_hz"),axis),2)+" Hz",std::abs(wall)>1e-6?orange_:muted_,.95);y+=33;
       }
       label(g,left,y,"纵向反力 Fx "+number(element(child(info,"wrench_b"),0),3)+" N",cyan_);y+=27;
       label(g,left,y,"附加俯仰力矩 M "+number(element(child(info,"wrench_b"),4),3)+" N·m",cyan_);y+=32;
       label(g,left,y,"Y向晃荡与壁面接触未启用。",muted_);y+=30;
       label(g,left,y,"相对模态能量 "+number(value(info,"relative_energy_J"),3)+" J；泵流量仍按原模型计算。",muted_,.94);
      }

      if(monitor_page_==7){
       const auto& wave=child(packet(),"disturbance");const bool enabled=wave.get<bool>("enabled",false);
       label(g,left,y,enabled?"垂向正弦扰动已启用":"垂向正弦扰动已关闭",enabled?cyan_:muted_,1.15);y+=38;
       label(g,left,y,"Fz = 600 sin(2π (t − t₀)) N",cyan_,1.25);y+=39;
       label(g,left,y,"幅值 600 N；周期 1 s；范围 −600 ～ +600 N");y+=32;
       label(g,left,y,"NED 垂向，向下为正；作用于艇体参考点 O。");y+=32;
       label(g,left,y,"时间采用仿真时间；启用时从零相位开始。",muted_);y+=40;
       const double force=value(wave,"instant_N");label(g,left,y,"当前垂向力 "+number(force,2)+" N",cyan_,1.3);y+=37;
       const float rail=inner-32,mid=left+16+rail/2;rectangle(left+16,y,rail,24,glm::vec4(.65,.79,.84,1));
       const float extent=rail*.5*std::clamp(force/600.,-1.,1.);rectangle(std::min(mid,mid+extent),y,std::abs(extent),24,cyan_);rectangle(mid-1,y-4,2,32,muted_);y+=39;
       label(g,left,y,"−600 N（向上）                         +600 N（向下）",muted_);y+=40;
       for(int i=0;i<3;++i){const char* names[]={"艇体系 Fx","艇体系 Fy","艇体系 Fz"};label(g,left,y,std::string(names[i])+"  "+number(element(child(wave,"force_b_N"),i),3)+" N");y+=27;}
      }

    }
    static std::string scientific(double v){std::ostringstream s;s<<std::scientific<<std::setprecision(2)<<v;return s.str();}
    void controls(sf::IMGUI* g,float x,float y,float w,float bottom){panel(x,y,w,bottom-y);label(g,x+12,y+8,"参数与仿真控制 · V14 手动开环",cyan_,1.2);y+=39;
      const char* actions[]={"运行","暂停","单步","应用初态","复位","保存会话","恢复会话","导出曲线"};const int ids[]={0,1,2,5,6,7,8,10};
      for(int i=0;i<8;++i)if(button(g,ids[i],x+12+(i%3)*(w-24)/3,y+(i/3)*30,(w-32)/3,25,actions[i])){switch(ids[i]){case 0:action("run");break;case 1:action("pause");break;case 2:action("step");break;case 5:apply_initial();break;case 6:editor_.cancel();action("reset");break;case 7:action("save_session");break;case 8:action("load_session");break;case 10:action("export_csv");break;}}
      const bool wave=packet().get<bool>("disturbance.enabled",false);if(button(g,15,x+12+2*(w-24)/3,y+60,(w-32)/3,25,wave?"关闭垂向扰动":"启用垂向扰动")){action(wave?"disturbance_off":"disturbance_on");monitor_page_=7;plot_page_=5;}
      y+=98;for(int i=0;i<2;++i)if(button(g,20+i,x+12+i*(w-24)/2,y,(w-30)/2,26,(i==control_page_?"● ":"")+std::string(i?"初态编辑":"操纵输入"))){if(commit_edit())control_page_=i;}y+=41;
      if(control_page_==0){const char* labels[]={"前折叠角 [°]","后折叠角 [°]","下尾推转速 [rpm]","上尾推转速 [rpm]","尾舵指令 [°]","前活塞行程 [m]","后活塞行程 [m]","小尾舵角 [°]","左前襟翼/均值 [°]","右前襟翼/均值 [°]","左后襟翼/均值 [°]","右后襟翼/均值 [°]","前泵流量 [0~1]","后泵流量 [0~1]","左侧翼整翼转角 [°]","右侧翼整翼转角 [°]","前泵启停 [0/1]","后泵启停 [0/1]"};
       const double lo[]={0,0,-6000,-6000,-25,0,0,-25,-20,-20,-20,-20,0,0,-15,-15,0,0},hi[]={50,50,6800,6800,25,.2,.2,25,20,20,20,20,1,1,15,15,1,1};float col=(w-38)/2;
       for(int i=0;i<18;++i){float row_y=y+(i%9)*47;row(g,x+12+(i/9)*(col+14),row_y,col,100+10*i,controls_[i],lo[i],hi[i],labels[i],i==2||i==3||i>=16?0:i==5||i==6?3:i==12||i==13?2:1,true,47);}
       y+=9*47+12;float row_y=y;row(g,x+12,row_y,col,300,sample_,.001,1,"采样周期 [s]",3);
       const bool lowered=packet().get<bool>("prop_pair_mount.enabled",false);
       if(button(g,16,x+26+col,y,col,35,lowered?"双推进器整体下移：开":"双推进器整体下移：关"))action(lowered?"prop_pair_lower_off":"prop_pair_lower_on");
       y=row_y+8;
       if(button(g,9,x+12,y,(w-30)/2,27,"停止双尾推与双泵")){editor_.cancel();controls_[2]=controls_[3]=controls_[12]=controls_[13]=0;changed();}
       const bool slosh=packet().get<bool>("slosh.enabled",false);if(button(g,11,x+18+(w-30)/2,y,(w-30)/2,27,slosh?"关闭晃荡演示":"启用晃荡演示")){action(slosh?"slosh_off":"slosh_on");monitor_page_=6;plot_page_=4;}y+=33;
       const char* demo[]={"施加X向扰动","半舱观察","返回原会话"};for(int i=0;i<3;++i)if(button(g,12+i,x+12+i*(w-24)/3,y,(w-32)/3,25,demo[i])){action(i==0?"slosh_kick":i==1?"slosh_preview":"slosh_return");monitor_page_=6;plot_page_=4;}
       
      }else{const char* labels[]={"x [m]","y [m]","z 深度 [m]","φ [rad]","θ [rad]","ψ [rad]","u [m/s]","v [m/s]","w [m/s]","p [rad/s]","q [rad/s]","r [rad/s]","舱水体积 [m³]"};
       label(g,x+12,y,"初始状态（可编辑，点击“应用初态”后生效）",cyan_);y+=30;
       for(int i=0;i<13;++i){float at=y+i*31;const Rect box{x+w-172,at,155,24};fields_.push_back({500+10*i,box,&initial_[i],i==12?0:-1e9,i==12?value(packet(),"capacity",1):1e9,false});label(g,x+18,at+3,labels[i]);rectangle(box.x,box.y,box.w,box.h,editor_.id==500+10*i?glm::vec4(.12,.31,.40,1):glm::vec4(.87,.92,.94,1));label(g,box.x+5,at+3,editor_.id==500+10*i?editor_.display():number(initial_[i],6),editor_.id==500+10*i?glm::vec4(1):glm::vec4(-1.f));}
       y+=13*31+16;label(g,x+12,y,"剩余舱容自动初始化为空气，无需手动填写气量。",muted_);y+=28;label(g,x+12,y,"复位回到最后应用的初态，不采用尚未应用的编辑。",muted_);
      }
      auto error=packet().get<std::string>("error","");std::string feedback=!editor_.error().empty()?editor_.error():!error.empty()?error:pending_apply_?"正在更新输入…":notice_.find("已保存")!=std::string::npos||notice_.find("已导出")!=std::string::npos||notice_.find("正在恢复")!=std::string::npos?notice_:"";
      if(feedback.size()>150){feedback=feedback.substr(0,150);while(!g_utf8_validate(feedback.data(),feedback.size(),nullptr)&&!feedback.empty())feedback.pop_back();}label(g,x+12,bottom-18,feedback,!error.empty()||dirty_?orange_:cyan_,.94);
    }
    using Column=V14PlotHistory::Column;
    struct ChartData {std::vector<Column> lines;Column x=V14PlotHistory::Time;std::string title;bool reverse=false;};
    struct PlotDrawing {uint64_t source=std::numeric_limits<uint64_t>::max(),buffer=0;float x=0,y=0,w=0,h=0,low=0,high=1;double start=0,end=1;bool valid=false;std::vector<std::vector<glm::vec2>> points;};
    std::vector<ChartData> chart_data_;std::map<int,PlotDrawing> plot_drawings_;uint64_t chart_history_=std::numeric_limits<uint64_t>::max(),drawing_serial_=0;int chart_page_=-1;
    void plot(sf::IMGUI* g,float x,float y,float w,float h,int id,const ChartData& data){
      panel(x,y,w,h);label(g,x+10,y+6,data.title,cyan_,1.05);
      if(data.lines.empty()||plot_history_.size()<2){label(g,x+10,y+48,"运行 / 单步后记录完整采样",muted_);return;}
      auto& view=plot_drawings_[id];const float left=x+64,top=y+31,right=x+w-12,bottom=y+h-31;
      if(view.source!=plot_generation_||view.x!=x||view.y!=y||view.w!=w||view.h!=h){
       view.source=plot_generation_;view.x=x;view.y=y;view.w=w;view.h=h;view.buffer=++drawing_serial_;view.points.clear();
       float low=std::numeric_limits<float>::infinity(),high=-low;for(auto c:data.lines){const auto& column=plot_history_.columns[c];auto bounds=column.range(0,column.size());if(bounds.low!=~size_t(0)){low=std::min(low,float(column[bounds.low]));high=std::max(high,float(column[bounds.high]));}}view.valid=std::isfinite(low);if(!view.valid)return;
       float span=std::max(1e-5f,high-low);view.low=low-span*.08;view.high=high+span*.08;
       const auto& xs=plot_history_.columns[data.x];
       if(data.x==V14PlotHistory::Time){view.start=xs[0];view.end=xs[xs.size()-1];}
       else {auto bounds=xs.range(0,xs.size());if(bounds.low==~size_t(0)){view.valid=false;return;}view.start=xs[bounds.low];view.end=xs[bounds.high];}
       if(view.end<=view.start)view.end=view.start+1e-5;
       for(auto c:data.lines){const auto& column=plot_history_.columns[c];auto selected=plot_history_.visible(c,data.x,size_t(std::max(1.f,right-left)));std::vector<glm::vec2> points;points.reserve(selected.size());
        for(auto i:selected){double t=xs[i],v=column[i];if(!std::isfinite(t)||!std::isfinite(v))continue;points.emplace_back(left+(t-view.start)/(view.end-view.start)*(right-left),data.reverse?top+(v-view.low)/(view.high-view.low)*(bottom-top):top+(view.high-v)/(view.high-view.low)*(bottom-top));}view.points.push_back(std::move(points));}

      }
      if(!view.valid)return;
      for(int i=0;i<3;++i){float yy=top+(bottom-top)*i/2;rectangle(left,yy,right-left,1,glm::vec4(.73,.79,.81,1));label(g,x+4,yy-8,number(data.reverse?view.low+(view.high-view.low)*i/2:view.high-(view.high-view.low)*i/2,3),muted_,.86);}
      const glm::vec4 colors[]={glm::vec4(.04,.49,.63,1),glm::vec4(.85,.26,.15,1),glm::vec4(.22,.32,.78,1)};
      for(size_t k=0;k<view.points.size();++k)text_.line(view.points[k],colors[k%3],id*4+k,view.buffer);
      label(g,left,y+h-22,number(view.start,2),muted_,.9);label(g,x+w-105,y+h-22,number(view.end,2)+(data.x==V14PlotHistory::Time?" s":" m"),muted_,.9);
    }
    void charts(sf::IMGUI* g,int width,float y,float height){
      const char* tabs[]={"运动曲线","六自由度载荷曲线","舱水与双泵曲线","初态与原始状态","X向晃荡/撞壁","垂向扰动"};for(int i=0;i<6;++i)if(button(g,50+i,10+i*180,y,174,26,(plot_page_==i?"● ":"")+std::string(tabs[i])))plot_page_=i;y+=32;height-=32;
      if(plot_page_==3){panel(10,y,width-20,height);const char* names[]={"x [m]","y [m]","z [m]","φ [rad]","θ [rad]","ψ [rad]","u [m/s]","v [m/s]","w [m/s]","p [rad/s]","q [rad/s]","r [rad/s]","舱水体积 [m³]","气量等效体积 [m³]"};for(int i=0;i<14;++i){float xx=24+(i/7)*(width-42)/2,yy=y+13+(i%7)*27;label(g,xx,yy,names[i],cyan_);label(g,xx+215,yy,"初态 "+number(element(child(packet(),"initial"),i),7));label(g,xx+485,yy,"当前 "+number(element(child(packet(),"state"),i),7));}return;}
      const int count=plot_page_==5?1:plot_page_==1?6:3;
      if(chart_page_!=plot_page_||chart_history_!=history_revision_){
       chart_page_=plot_page_;chart_history_=history_revision_;++plot_generation_;chart_data_.clear();chart_data_.resize(count);
       const char* motion[]={"纵向轨迹 x-z [m]（深度向下）","前向速度 u [m/s]","姿态与折叠角 [°]：横滚 / 俯仰 / 折叠"};const char* loads[]={"纵向力 Fx [N]","横向力 Fy [N]","垂向力 Fz [N]","横滚力矩 K [N·m]","俯仰力矩 M [N·m]","偏航力矩 N [N·m]"};const char* water[]={"舱水质量 [kg]","前 / 后两泵实际流量 [L/min]","左右对称性监测 y [m]"};
       const char* slosh[]={"X向晃荡位移 [mm]","对艇体的X向反力 [N]","X向壁面接触力 [N]"};
       using H=V14PlotHistory;
       for(int j=0;j<count;++j){auto& data=chart_data_[j];data.title=plot_page_==5?"NED 垂向扰动力 [N]（向下为正）":plot_page_==4?slosh[j]:plot_page_==0?motion[j]:plot_page_==1?loads[j]:water[j];data.reverse=plot_page_==0&&j==0;
        if(plot_page_==0){if(j==0){data.x=H::PathX;data.lines={H::Depth};}if(j==1)data.lines={H::Speed};if(j==2)data.lines={H::Roll,H::Pitch,H::Fold};}
        if(plot_page_==1)data.lines={Column(H::Load0+j)};
        if(plot_page_==2){if(j==0)data.lines={H::Water};if(j==1)data.lines={H::PumpFront,H::PumpRear};if(j==2)data.lines={H::Lateral};}
        if(plot_page_==4)data.lines={j==0?H::SloshX:j==1?H::SloshForce:H::SloshWall};
        if(plot_page_==5)data.lines={H::Disturbance};
       }
      }
      float w=(width-20.f)/count;for(int j=0;j<count;++j)plot(g,10+j*w,y,w-5,height,400+j,chart_data_[j]);
    }

public:
    double consume_ms=0,paint_ms=0,chart_ms=0;
    size_t history_size()const{return history_.size();}
    uint64_t history_hash()const{return history_hash_;}
    size_t plotted_points()const{if(plot_page_==3)return 0;size_t n=0;for(const auto& plot:plot_drawings_)if(plot.second.source==plot_generation_)for(const auto& line:plot.second.points)n+=line.size();return n;}
    void draw(sf::IMGUI* g,int width,int height){const auto started=std::chrono::steady_clock::now();consume();const auto consumed=std::chrono::steady_clock::now();consume_ms=std::chrono::duration<double,std::milli>(consumed-started).count();fields_.clear();buttons_.clear();sliders_.clear();drawing_width_=width;drawing_height_=height;text_.begin(width,height);const float chart_y=height-257,left_w=590,right_w=600;
      panel(10,8,width-20,64);const char* titles[]={"仿真时间 [s]","前向速度 u [m/s]","参考点深度 z [m]","双尾推总推力 [N]","主翼垂向承载比 [%]"};for(int i=0;i<5;++i){float x=24+i*(width-36.f)/5;label(g,x,12,titles[i],muted_,1.05);label(g,x,32,number(element(child(packet(),"dashboard.summary"),i),2),cyan_,1.7);}
      controls(g,10,82,left_w,chart_y-10);monitor(g,width-right_w-10,82,right_w,chart_y-10);
      float center=left_w+24;label(g,center,90,"V14 排水几何、浮心与机构",glm::vec4(1),1.05);
      const double wall=value(packet(),"step_wall"),dt=value(packet(),"dt",.02);label(g,center,chart_y-42,(packet().get<bool>("running",false)?"运行中":"已暂停")+std::string("  |  t = ")+number(value(packet(),"time"),3)+" s  |  实时倍率 "+number(wall>0?dt/wall:0,2)+"×",glm::vec4(1),1.02);
      const auto chart_started=std::chrono::steady_clock::now();charts(g,width,chart_y,height-chart_y-16);chart_ms=std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-chart_started).count();clicks_.clear();
      static std::string audit;std::string signature=std::to_string(revision_)+":"+std::to_string(monitor_page_)+":"+std::to_string(plot_page_)+":"+std::to_string(control_page_)+":"+std::to_string(editor_.id)+":"+command_json(controls_)+":"+std::to_string(dirty_)+":"+std::to_string(table_scroll_);
      if(audit!=signature){audit=signature;std::ofstream out(results_+"/native_hud_state.json.tmp");out<<"{\"revision\":"<<revision_<<",\"controls\":"<<command_json(controls_)<<",\"monitor_page\":"<<monitor_page_<<",\"plot_page\":"<<plot_page_<<",\"control_page\":"<<control_page_<<",\"scroll\":"<<table_scroll_<<",\"active_edit\":"<<editor_.id<<",\"sample\":"<<sample_<<",\"dirty\":"<<(dirty_?"true":"false")<<",\"connected\":"<<(connected_?"true":"false")<<",\"width\":"<<width<<",\"height\":"<<height<<",\"fields\":[";
       bool first=true;for(const auto& f:fields_){if(!first)out<<',';first=false;out<<"{\"id\":"<<f.id<<",\"x\":"<<f.box.x<<",\"y\":"<<f.box.y<<",\"w\":"<<f.box.w<<",\"h\":"<<f.box.h<<"}";}out<<"],\"buttons\":[";first=true;for(const auto& b:buttons_){if(!first)out<<',';first=false;out<<"{\"id\":"<<b.id<<",\"x\":"<<b.box.x<<",\"y\":"<<b.box.y<<",\"w\":"<<b.box.w<<",\"h\":"<<b.box.h<<"}";}out<<"]}";out.close();std::filesystem::rename(results_+"/native_hud_state.json.tmp",results_+"/native_hud_state.json");}

      text_.end();paint_ms=std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-consumed).count();
    }
};
