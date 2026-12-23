// Offline display checks only: never step the simulation or alter its state.
#include "plot_history.hpp"
#include "history_json.hpp"
#include <boost/property_tree/json_parser.hpp>
#include <cassert>
#include <chrono>
#include <fstream>
#include <iostream>
#include <random>
#include <sstream>
#include <set>
using Clock=std::chrono::steady_clock;
static volatile double observed=0;
template<class F>double elapsed(F f,int repeats=1){auto start=Clock::now();for(int i=0;i<repeats;++i)f();return std::chrono::duration<double,std::milli>(Clock::now()-start).count()/repeats;}
static std::vector<size_t> reference(const V14PlotHistory& h,V14PlotHistory::Column y,V14PlotHistory::Column x,size_t pixels){
 const size_t n=h.size();if(n<=4*pixels){std::vector<size_t> result(n);for(size_t i=0;i<n;++i)result[i]=i;return result;}
 const auto& times=h.columns[V14PlotHistory::Time];std::set<size_t> kept;size_t begin=0;
 for(size_t bin=0;bin<pixels&&begin<n;++bin){size_t end=begin;const double bound=times[0]+(times[n-1]-times[0])*double(bin+1)/pixels;
  if(bin+1==pixels)end=n;else if(times[n-1]>times[0])while(end<n&&times[end]<bound)++end;else end=n*(bin+1)/pixels;
  if(end==begin)continue;kept.insert(begin);kept.insert(end-1);
  for(auto c:{x,y}){if(c==V14PlotHistory::Time)continue;size_t low=~size_t(0),high=low;
   for(size_t i=begin;i<end;++i){double v=h.columns[c][i];if(!std::isfinite(v))continue;if(low==~size_t(0)||v<h.columns[c][low])low=i;if(high==~size_t(0)||v>h.columns[c][high])high=i;}
   if(low!=~size_t(0)){kept.insert(low);kept.insert(high);}
  }
  begin=end;
 }
 return {kept.begin(),kept.end()};
}
int main(int argc,char** argv){
 assert(argc==2);std::ifstream file(argv[1]);std::string text((std::istreambuf_iterator<char>(file)),{});
 auto direct=v14_history_json::parse(text);assert(!direct.rows.empty());
 boost::property_tree::ptree tree;std::istringstream input(text);boost::property_tree::read_json(input,tree);
 assert(tree.get<long long>("epoch")==direct.epoch);uint64_t a=14695981039346656037ULL,b=a;size_t k=0;
 for(const auto& row:tree.get_child("rows")){V14HistorySample sample(row.second);sample.hash_into(a);direct.rows[k++].hash_into(b);}assert(k==direct.rows.size());assert(a==b);
 double old_json=elapsed([&]{boost::property_tree::ptree p;std::istringstream in(text);boost::property_tree::read_json(in,p);uint64_t hash=0;for(const auto& row:p.get_child("rows"))V14HistorySample(row.second).hash_into(hash);observed=hash;},3);
 double new_json=elapsed([&]{auto p=v14_history_json::parse(text);uint64_t hash=0;for(const auto& row:p.rows)row.hash_into(hash);observed=hash;},3);
 std::mt19937 rng(197);V14PlotSeries series;std::vector<double> values;
 for(size_t i=0;i<12000;++i){double value=i%19?std::sin(i*.137)*double(rng()%1000):std::numeric_limits<double>::quiet_NaN();series.append(value);values.push_back(value);
  if(i%17==0)for(int trial=0;trial<8;++trial){size_t begin=rng()%(i+1),end=begin+1+rng()%(i+1-begin),low=~size_t(0),high=low;
   for(size_t j=begin;j<end;++j){if(!std::isfinite(values[j]))continue;if(low==~size_t(0)||values[j]<values[low])low=j;if(high==~size_t(0)||values[j]>values[high])high=j;}
   auto bounds=series.range(begin,end);assert(bounds.low==low&&bounds.high==high);
  }
 }
 series.clear();series.append(42);assert(series.range(0,1).low==0&&series[0]==42);
 using H=V14PlotHistory;H h;double t=0;
 for(size_t i=0;i<55289;++i){auto row=direct.rows[i%direct.rows.size()];t+=i%13?.02:.11;row.time=t;
  row.state[0]=5*std::sin(i*.023);row.state[2]=std::cos(i*.117);row.vertical_force_N=i==27123?9999:600*std::sin(2*3.14159265358979323846*t);h.append(row);
 }
 for(size_t pixels:{1,7,311,539,1779})for(auto c:{H::Depth,H::Disturbance,H::SloshWall})for(auto x:{H::Time,H::PathX}){auto result=h.visible(c,x,pixels);assert(result==reference(h,c,x,pixels));assert(result.size()<=(x==H::Time?4:6)*pixels);}
 auto index=h.visible(H::Disturbance,H::Time,539);assert(std::find(index.begin(),index.end(),27123)!=index.end());
 const auto old_plot=[&]{for(auto c:{H::Speed,H::Roll,H::Pitch,H::Fold}){std::vector<float> vertices;vertices.reserve(4*h.size());double low=1e99,high=-1e99;for(size_t i=0;i<h.size();++i){auto v=h.columns[c][i];low=std::min(low,v);high=std::max(high,v);}for(size_t i=0;i<h.size();++i){vertices.push_back(h.columns[H::Time][i]);vertices.push_back(h.columns[c][i]);vertices.push_back(0);vertices.push_back(0);}observed=vertices.back()+low+high;}};
 const auto new_plot=[&]{for(auto c:{H::Speed,H::Roll,H::Pitch,H::Fold}){const auto& series=h.columns[c];auto bounds=series.range(0,series.size());auto selected=h.visible(c,H::Time,539);std::vector<float> vertices;vertices.reserve(4*selected.size());for(auto i:selected){vertices.push_back(h.columns[H::Time][i]);vertices.push_back(series[i]);vertices.push_back(0);vertices.push_back(0);}observed=vertices.back()+series[bounds.low]+series[bounds.high];}};
 const double old_plot_ms=elapsed(old_plot,12),new_plot_ms=elapsed(new_plot,12);
 const double append_ms=elapsed([&]{auto row=direct.rows[0];row.time=t+=.02;h.append(row);},512);
 std::cout<<"{\"passed\":true,\"simulation_advanced\":false,\"json_rows\":"<<direct.rows.size()<<",\"double_hash_identical\":true,\"range_extrema_checked\":true,\"pixel_bin_extrema_match\":true,\"isolated_peak_preserved\":true,\"old_json_ms\":"<<old_json<<",\"new_json_ms\":"<<new_json<<",\"samples\":55289,\"old_plot_rebuild_ms\":"<<old_plot_ms<<",\"new_plot_rebuild_ms\":"<<new_plot_ms<<",\"append_one_sample_ms\":"<<append_ms<<",\"one_time_plot_vertices\":"<<index.size()<<"}\n";
 h.clear();assert(h.size()==0&&h.visible(H::Depth,H::Time,100).empty());
}
