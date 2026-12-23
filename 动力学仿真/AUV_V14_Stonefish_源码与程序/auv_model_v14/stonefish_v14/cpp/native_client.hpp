#pragma once
#include <boost/property_tree/ptree.hpp>
#include <boost/property_tree/json_parser.hpp>
#include <sys/socket.h>
#include <arpa/inet.h>
#include <unistd.h>
#include <atomic>
#include <chrono>
#include <condition_variable>
#include <deque>
#include <fstream>
#include <memory>
#include <mutex>
#include <sstream>
#include <thread>
#include <vector>
#include <filesystem>
#include <cstdlib>
#include "history_sample.hpp"
#include "history_json.hpp"
using V14Tree=boost::property_tree::ptree;
class NativeClient {
 struct Action{std::string body;bool controls=false;};
 std::atomic<bool> stop_{false};std::thread thread_;std::mutex mutex_;std::condition_variable wake_;std::deque<Action> actions_;
 V14Tree inflight_;bool awaiting_controls_=false;
 std::shared_ptr<const V14Tree> latest_;std::deque<V14HistorySample> pending_;bool reset_pending_=false;
 std::string notice_="正在连接 V14 模型…",audit_,signature_;size_t cursor_=0;long generation_=0;long long epoch_=-1;
 static std::string http(const std::string& method,const std::string& path,const std::string& body=""){
  int fd=socket(AF_INET,SOCK_STREAM,0);if(fd<0)throw std::runtime_error("无法创建本机通信");
  struct Close{int fd;~Close(){close(fd);}} close_fd{fd};timeval timeout{2,0};setsockopt(fd,SOL_SOCKET,SO_RCVTIMEO,&timeout,sizeof(timeout));setsockopt(fd,SOL_SOCKET,SO_SNDTIMEO,&timeout,sizeof(timeout));
  sockaddr_in addr{};addr.sin_family=AF_INET;addr.sin_addr.s_addr=htonl(INADDR_LOOPBACK);const char* port=getenv("V14_CONTROL_PORT");addr.sin_port=htons(port?std::stoi(port):8140);
  if(connect(fd,reinterpret_cast<sockaddr*>(&addr),sizeof(addr)))throw std::runtime_error("V14 模型服务尚未就绪");
  std::string request=method+" "+path+" HTTP/1.0\r\nHost: 127.0.0.1\r\nConnection: close\r\nContent-Type: application/json\r\nContent-Length: "+std::to_string(body.size())+"\r\n\r\n"+body;
  size_t sent=0;while(sent<request.size()){auto n=::send(fd,request.data()+sent,request.size()-sent,MSG_NOSIGNAL);if(n<=0)throw std::runtime_error("V14 指令发送失败");sent+=n;}
  std::string response;char data[16384];ssize_t n;while((n=recv(fd,data,sizeof(data),0))>0)response.append(data,n);
  auto header=response.find("\r\n\r\n");if(header==std::string::npos)throw std::runtime_error("V14 响应无效");
  auto content=response.substr(header+4);if(response.find(" 200 ")>response.find("\r\n")){V14Tree error;std::istringstream in(content);boost::property_tree::read_json(in,error);throw std::runtime_error(error.get<std::string>("error","V14 操作失败"));}return content;
 }
 static V14Tree parse(const std::string& text){V14Tree tree;std::istringstream input(text);boost::property_tree::read_json(input,tree);return tree;}
 static bool matches(const V14Tree& expected,const V14Tree& actual){
  if(expected.empty()){auto a=expected.get_value_optional<double>(),b=actual.get_value_optional<double>();return a&&b?std::abs(*a-*b)<1e-9:expected.data()==actual.data();}
  if(expected.begin()->first.empty()){if(expected.size()!=actual.size())return false;auto b=actual.begin();for(const auto& a:expected){if(!matches(a.second,b->second))return false;++b;}return true;}
  for(const auto& item:expected){auto value=actual.get_child_optional(item.first);if(!value||!matches(item.second,*value))return false;}return true;
 }
 void loop(){while(!stop_){bool running=false,catching_up=false;try{
   while(!stop_){Action action;{std::lock_guard<std::mutex> lock(mutex_);if(actions_.empty()||(actions_.front().controls&&awaiting_controls_))break;action=std::move(actions_.front());actions_.pop_front();}
    auto response=parse(http("POST","/api/action",action.body));if(action.controls){inflight_=parse(action.body);inflight_.erase("action");awaiting_controls_=true;}
    std::lock_guard<std::mutex> lock(mutex_);notice_=response.get<std::string>("notice","指令已提交");++generation_;std::ofstream(audit_,std::ios::app)<<action.body<<"\n";
   }
   auto state=std::make_shared<V14Tree>(parse(http("GET","/api/ui/state")));size_t count=state->get<size_t>("history_count",0);long long epoch=state->get<long long>("history_epoch");running=state->get<bool>("running",false);
   if(awaiting_controls_&&(matches(inflight_,*state)||!state->get<std::string>("error","").empty()))awaiting_controls_=false;
   const bool reset=epoch!=epoch_||count<cursor_;if(reset){epoch_=epoch;cursor_=0;}
   const std::string signature=state->get<std::string>("revision","")+":"+state->get<std::string>("running","")+":"+state->get<std::string>("status","")+":"+state->get<std::string>("error","")+":"+state->get<std::string>("focus_revision","")+":"+std::to_string(count)+":"+std::to_string(epoch);
   {std::lock_guard<std::mutex> lock(mutex_);if(reset){pending_.clear();reset_pending_=true;++generation_;}if(signature!=signature_){latest_=state;signature_=signature;++generation_;}}
   // Return to action processing between history pages. A long imported
   // trajectory must never monopolize the same thread that submits controls.
   while(cursor_<count&&!stop_){
    {std::lock_guard<std::mutex> lock(mutex_);if(!actions_.empty()&&(!actions_.front().controls||!awaiting_controls_))break;}
    auto packet=v14_history_json::parse(http("GET","/api/ui/history?from="+std::to_string(cursor_)+"&epoch="+std::to_string(epoch)));
    if(packet.epoch!=epoch)throw std::runtime_error("正在同步曲线…");if(packet.rows.empty())break;cursor_+=packet.rows.size();
    {std::lock_guard<std::mutex> lock(mutex_);pending_.insert(pending_.end(),std::make_move_iterator(packet.rows.begin()),std::make_move_iterator(packet.rows.end()));++generation_;}
    break;
   }
   catching_up=cursor_<count;
  }catch(const std::exception& e){std::lock_guard<std::mutex> lock(mutex_);notice_=e.what();++generation_;}
  std::unique_lock<std::mutex> lock(mutex_);wake_.wait_for(lock,std::chrono::milliseconds(catching_up?0:awaiting_controls_?25:running?50:100),[&]{return stop_||(!actions_.empty()&&(!actions_.front().controls||!awaiting_controls_));});
 }}
public:
 explicit NativeClient(const std::string& results):audit_(results+"/native_actions.jsonl"){thread_=std::thread([this]{loop();});}
 ~NativeClient(){stop_=true;wake_.notify_all();if(thread_.joinable())thread_.join();}
 void send(const std::string& body){std::lock_guard<std::mutex> lock(mutex_);const bool pause=body.find("\"pause\"")!=std::string::npos;if(pause)actions_.push_front({body,false});else actions_.push_back({body,false});notice_="正在提交…";++generation_;wake_.notify_one();}
 void send_controls(const std::string& body){std::lock_guard<std::mutex> lock(mutex_);if(!actions_.empty()&&actions_.back().controls)actions_.back().body=body;else actions_.push_back({body,true});notice_="正在更新输入…";++generation_;wake_.notify_one();}
 bool snapshot(std::shared_ptr<const V14Tree>& state,std::vector<V14HistorySample>& delta,bool& reset,std::string& notice,long& generation){
  std::lock_guard<std::mutex> lock(mutex_);if(generation==generation_&&pending_.empty())return false;
  generation=generation_;state=latest_;delta.clear();const auto count=std::min(size_t(512),pending_.size());delta.reserve(count);
  for(size_t i=0;i<count;++i){delta.push_back(std::move(pending_.front()));pending_.pop_front();}
  reset=reset_pending_;reset_pending_=false;notice=notice_;return true;
 }
};
