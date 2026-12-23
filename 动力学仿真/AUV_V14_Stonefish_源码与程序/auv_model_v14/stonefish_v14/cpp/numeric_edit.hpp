#pragma once
#include <SDL2/SDL.h>
#include <algorithm>
#include <cmath>
#include <iomanip>
#include <sstream>
#include <string>

// Draft text is independent of live telemetry and the applied model value.
// Printable characters come from SDL_TEXTINPUT, not keyboard layout guesses.
class NumericEdit {
    double* target_=nullptr;
    double low_=0,high_=0;
    size_t caret_=0,anchor_=0;
    std::string text_,error_;
    void erase_selection() {
        const auto a=std::min(caret_,anchor_),b=std::max(caret_,anchor_);
        text_.erase(a,b-a);caret_=anchor_=a;
    }
public:
    int id=-1;
    bool control=false;
    bool active()const {return target_!=nullptr;}
    const std::string& text()const {return text_;}
    const std::string& error()const {return error_;}
    bool selected()const {return caret_!=anchor_;}
    std::string display()const {auto result=text_;result.insert(caret_,"|");return result;}
    void begin(int field,double& target,double lo,double hi,bool actuator) {
        id=field;target_=&target;low_=lo;high_=hi;control=actuator;error_.clear();
        std::ostringstream out;out<<std::setprecision(12)<<target;text_=out.str();
        anchor_=0;caret_=text_.size();
    }
    void cancel() {target_=nullptr;id=-1;error_.clear();}
    bool commit(bool& dirty) {
        if(!active())return true;
        try {
            size_t used=0;const double v=std::stod(text_,&used);
            if(used!=text_.size() || !std::isfinite(v) || v<low_ || v>high_)throw std::invalid_argument("range");
            if(*target_!=v) {*target_=v;if(control)dirty=true;}
            cancel();return true;
        } catch(const std::exception&) {
            std::ostringstream out;out<<"Enter a number in ["<<low_<<", "<<high_<<"]";error_=out.str();return false;
        }
    }
    void insert(std::string value) {
        // Accept decimal comma from locale/keypad text. Paste surrounding
        // whitespace is harmless; embedded whitespace remains invalid.
        const auto first=value.find_first_not_of(" \t\r\n");
        if(first==std::string::npos)return;
        value=value.substr(first,value.find_last_not_of(" \t\r\n")-first+1);
        std::replace(value.begin(),value.end(),',','.');
        if(value.find_first_not_of("0123456789.+-eE")!=std::string::npos)return;
        if(text_.size()-std::max(caret_,anchor_)+std::min(caret_,anchor_)+value.size()>48)return;
        erase_selection();text_.insert(caret_,value);caret_+=value.size();anchor_=caret_;error_.clear();
    }
    void key(SDL_Keycode key,SDL_Keymod modifiers) {
        const bool ctrl=modifiers&KMOD_CTRL,shift=modifiers&KMOD_SHIFT;
        if(ctrl && key==SDLK_a) {anchor_=0;caret_=text_.size();return;}
        if(ctrl && (key==SDLK_c || key==SDLK_x)) {
            if(selected())SDL_SetClipboardText(text_.substr(std::min(caret_,anchor_),std::max(caret_,anchor_)-std::min(caret_,anchor_)).c_str());
            if(key==SDLK_x)erase_selection();return;
        }
        if(ctrl && key==SDLK_v) {char* value=SDL_GetClipboardText();if(value){insert(value);SDL_free(value);}return;}
        if(key==SDLK_BACKSPACE || key==SDLK_DELETE) {
            if(selected())erase_selection();
            else if(key==SDLK_BACKSPACE && caret_>0){text_.erase(--caret_,1);anchor_=caret_;}
            else if(key==SDLK_DELETE && caret_<text_.size())text_.erase(caret_,1);
            error_.clear();return;
        }
        size_t next=caret_;
        if(key==SDLK_HOME)next=0;
        else if(key==SDLK_END)next=text_.size();
        else if(key==SDLK_LEFT)next=selected()&&!shift?std::min(caret_,anchor_):(caret_?caret_-1:0);
        else if(key==SDLK_RIGHT)next=selected()&&!shift?std::max(caret_,anchor_):std::min(caret_+1,text_.size());
        else return;
        caret_=next;if(!shift)anchor_=caret_;
    }
};
