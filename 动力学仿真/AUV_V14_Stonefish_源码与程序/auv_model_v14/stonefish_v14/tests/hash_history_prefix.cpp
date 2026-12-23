// Read-only archive check; supports additional samples appended after restore.
#include "native_client.hpp"
#include <iostream>
int main(int argc,char** argv){
 if(argc!=3)return 2;const size_t target=std::stoull(argv[2]);NativeClient client(argv[1]);
 long generation=-1;size_t count=0;uint64_t hash=14695981039346656037ULL;
 const auto deadline=std::chrono::steady_clock::now()+std::chrono::seconds(90);
 while(std::chrono::steady_clock::now()<deadline){
  std::shared_ptr<const V14Tree> state;std::vector<V14HistorySample> delta;bool reset=false;std::string notice;
  if(client.snapshot(state,delta,reset,notice,generation)){
   if(reset){count=0;hash=14695981039346656037ULL;}
   for(const auto& row:delta){if(count==target)break;row.hash_into(hash);++count;}
   if(count==target){std::cout<<"{\"count\":"<<count<<",\"hash\":\""<<std::hex<<hash<<"\"}\n";return 0;}
  }
  std::this_thread::sleep_for(std::chrono::milliseconds(1));
 }
 return 1;
}
