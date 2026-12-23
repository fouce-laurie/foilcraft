"""Check native history/control scheduling against an isolated mock service."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import json,os,subprocess,threading,time,struct,tempfile

ROOT=Path(__file__).resolve().parents[1]
COUNT=6001
phase=1
events=[]
applied=0
pending=None
state_requests=0
control_marker=None
def rows(start):
    return [dict(time=phase+i*.02,state=[0.]*14,wrench=[0.]*6,
                 model_wrench=[0.]*6,acceleration=[0.]*6,pump_flows_m3_s=[0.]*2,
                 slosh=[0.]*28,vertical_disturbance_N=float(i%3))
            for i in range(start,min(start+2000,COUNT))]
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def reply(self,value):
        raw=json.dumps(value).encode();self.send_response(200)
        self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
    def do_GET(self):
        global applied,pending,state_requests
        if self.path=='/api/ui/state':
            state_requests+=1
            if pending and time.monotonic()>=pending[1]:applied=pending[0];pending=None
            return self.reply(dict(history_count=COUNT,history_epoch=100+phase,
                                   running=False,revision=phase*10+applied,status='paused',error='',command={'value':applied},dt=.02))
        from urllib.parse import urlparse,parse_qs
        start=int(parse_qs(urlparse(self.path).query)['from'][0])
        events.append(('history',start));time.sleep(.05)
        self.reply(dict(epoch=100+phase,rows=rows(start)))
    def do_POST(self):
        global phase,pending
        body=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        events.append(('action',body['action']))
        if body['action']=='mock_reload':phase=2
        if body['action']=='command':
            pending=(body['command']['value'],time.monotonic()+.25)
            if body['command']['value']==1:control_marker.touch()
        self.reply(dict(ok=True))

source=r'''
#include "native_client.hpp"
#include <cassert>
#include <iostream>
int main(int argc,char** argv){
 NativeClient client(argv[1]);std::this_thread::sleep_for(std::chrono::milliseconds(10));client.send("{\"action\":\"pause\"}");
 client.send_controls("{\"action\":\"command\",\"command\":{\"value\":1}}");
 for(int i=0;i<1000&&!std::filesystem::exists(std::string(argv[1])+"/first_control_sent");++i)std::this_thread::sleep_for(std::chrono::milliseconds(1));
 assert(std::filesystem::exists(std::string(argv[1])+"/first_control_sent"));
 client.send_controls("{\"action\":\"command\",\"command\":{\"value\":2}}");
 long generation=-1;int resets=0;size_t count=0;uint64_t hash=14695981039346656037ULL,first=0;
 auto deadline=std::chrono::steady_clock::now()+std::chrono::seconds(10);
 while(std::chrono::steady_clock::now()<deadline){
  std::shared_ptr<const V14Tree> state;std::vector<V14HistorySample> delta;bool reset=false;std::string notice;
  if(client.snapshot(state,delta,reset,notice,generation)){
   assert(delta.size()<=512);if(reset){++resets;count=0;hash=14695981039346656037ULL;}
   for(const auto& row:delta){row.hash_into(hash);++count;}
   if(count==6001){if(resets==1){first=hash;client.send("{\"action\":\"mock_reload\"}");}
    else if(resets==2){std::cout<<"{\"resets\":2,\"rows_each\":6001,\"first_hash\":\""<<std::hex<<first<<"\",\"second_hash\":\""<<hash<<"\"}\n";return 0;}}
  }
  std::this_thread::sleep_for(std::chrono::milliseconds(1));
 }
 return 1;
}
'''
with tempfile.TemporaryDirectory(dir=ROOT/'build',prefix='history-scheduling-') as folder:
    folder=Path(folder);control_marker=folder/'first_control_sent';(folder/'check.cpp').write_text(source)
    subprocess.run(['g++','-std=c++17','-O2','-pthread','-I'+str(ROOT/'cpp'),
                    '-I'+str(ROOT/'runtime/octave/usr/include'),str(folder/'check.cpp'),
                    '-l:libjson-c.so.5','-o',str(folder/'check')],check=True)
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        output=subprocess.check_output([str(folder/'check'),str(folder)],
                env=dict(os.environ,V14_CONTROL_PORT=str(server.server_port)),timeout=15)
        result=json.loads(output)
    finally:server.shutdown();server.server_close()
assert state_requests<40,('Busy polling while waiting for controls',state_requests)
pause=events.index(('action','pause'))
assert sum(event[0]=='history' for event in events[:pause])<=1,events
for p,key in ((1,'first_hash'),(2,'second_hash')):
    hash_value=14695981039346656037
    for i in range(COUNT):
        values=[p+i*.02,0.,0.,*([0.]*14),*([0.]*6),*([0.]*6),*([0.]*6),*([0.]*2),*([0.]*28),float(i%3)]
        for byte in struct.pack('<'+str(len(values))+'d',*values):hash_value=((hash_value^byte)*1099511628211)&0xffffffffffffffff
    assert result[key]==format(hash_value,'x'),result
result.update(passed=True,controls_sent_before_history_backlog_finished=True,
              frame_import_limit=512,same_count_epoch_reload_without_loss=True,
              pending_controls_do_not_block_history_or_busy_poll=True,
              live_model_touched=False)
(ROOT/'results/ui3_scheduling_validation.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
