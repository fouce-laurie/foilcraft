#pragma once
#include "history_sample.hpp"
#include <algorithm>
#include <cmath>
#include <vector>
#include <deque>

// Display-only index. Every original double remains in the history/export.
// Complete power-of-two blocks keep exact extrema, so selecting visible peaks
// costs O(pixel width * log(samples)) rather than scanning every old sample.
class V14PlotSeries {
public:
 struct Bounds {size_t low=~size_t(0),high=~size_t(0);};
private:
 std::deque<double> values_;
 std::vector<std::deque<Bounds>> blocks_;
 Bounds leaf(size_t i)const{return std::isfinite(values_[i])?Bounds{i,i}:Bounds{};}
 Bounds merge(Bounds a,Bounds b)const {
  if(a.low==~size_t(0))return b;if(b.low==~size_t(0))return a;
  return {values_[a.low]<=values_[b.low]?a.low:b.low,
          values_[a.high]>=values_[b.high]?a.high:b.high};
 }
public:
 size_t size()const{return values_.size();}
 double operator[](size_t i)const{return values_[i];}
 void clear(){values_.clear();blocks_.clear();}
 void append(double value){
  values_.push_back(value);const size_t n=values_.size();
  for(size_t width=2,level=0;width<=n&&n%width==0;width*=2,++level){
   Bounds b;
   if(level==0)b=merge(leaf(n-2),leaf(n-1));
   else {const auto& previous=blocks_[level-1];b=merge(previous[previous.size()-2],previous.back());}
   if(blocks_.size()<=level)blocks_.emplace_back();blocks_[level].push_back(b);
  }
 }
 Bounds range(size_t begin,size_t end)const {
  Bounds result;
  while(begin<end){
   size_t width=1,level=0;
   while(width<=(end-begin)/2&&begin%(width*2)==0){width*=2;++level;}
   result=merge(result,width==1?leaf(begin):blocks_[level-1][begin/width]);begin+=width;
  }
  return result;
 }
};

class V14PlotHistory {
public:
 enum Column {Time,PathX,Depth,Speed,Roll,Pitch,Fold,Load0,Load1,Load2,Load3,Load4,Load5,Water,PumpFront,PumpRear,Lateral,SloshX,SloshForce,SloshWall,Disturbance,Count};
 std::array<V14PlotSeries,Count> columns;
 size_t size()const{return columns[Time].size();}
 void clear(){for(auto& column:columns)column.clear();}
 void append(const V14HistorySample& row){
  constexpr double degrees=180/3.14159265358979323846;
  const double values[]={row.time,row.state[0],row.state[2],row.state[6],
   row.state[3]*degrees,row.state[4]*degrees,row.fold_front_deg,
   row.model_wrench[0],row.model_wrench[1],row.model_wrench[2],row.model_wrench[3],row.model_wrench[4],row.model_wrench[5],
   row.water_mass_kg,60000*row.pump_flows_m3_s[0],60000*row.pump_flows_m3_s[1],row.state[1],
   1000*row.slosh[0],row.slosh[4],row.slosh[10],row.vertical_force_N};
  for(size_t c=0;c<Count;++c)columns[c].append(values[c]);
 }
 // Time bins include first/last and all extrema in chronological order.
 // For a returning x-z path include BOTH x and z extrema in each time bin.
 std::vector<size_t> visible(Column y,Column x,size_t pixels)const {
  std::vector<size_t> indices;const size_t n=size();if(!n)return indices;
  pixels=std::max(size_t(1),pixels);
  if(n<=4*pixels){indices.resize(n);for(size_t i=0;i<n;++i)indices[i]=i;return indices;}
  indices.reserve((x==Time?4:6)*pixels);
  const auto& times=columns[Time];const double start=times[0],duration=times[n-1]-start;
  size_t begin=0;
  for(size_t bin=0;bin<pixels&&begin<n;++bin){
   size_t end=n;
   if(bin+1<pixels){
    if(duration>0){const double bound=start+duration*(double(bin+1)/pixels);size_t low=begin,high=n;
     while(low<high){const size_t mid=low+(high-low)/2;if(times[mid]<bound)low=mid+1;else high=mid;}end=low;
    }else end=n*(bin+1)/pixels;
   }
   if(end==begin)continue;
   std::array<size_t,6> selected{begin,end-1,~size_t(0),~size_t(0),~size_t(0),~size_t(0)};
   auto b=columns[y].range(begin,end);selected[2]=b.low;selected[3]=b.high;
   if(x!=Time){b=columns[x].range(begin,end);selected[4]=b.low;selected[5]=b.high;}
   std::sort(selected.begin(),selected.end());
   for(auto i:selected)if(i!=~size_t(0)&&(indices.empty()||indices.back()!=i))indices.push_back(i);
   begin=end;
  }
  return indices;
 }
};
