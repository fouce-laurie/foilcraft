#pragma once
#include "history_sample.hpp"
#include <json-c/json.h>
#include <memory>
#include <algorithm>
#include <stdexcept>
#include <string>
#include <vector>

// Direct numeric JSON decoding: avoid constructing a ptree node/string for
// every scalar of every old sample. json-c retains IEEE double precision.
namespace v14_history_json {
inline json_object* get(json_object* value,const char* key){json_object* item=nullptr;json_object_object_get_ex(value,key,&item);return item;}
inline double number(json_object* value,double missing=0){return value?json_object_get_double(value):missing;}
template<size_t N>inline void array(json_object* row,const char* key,std::array<double,N>& out){
 auto* items=get(row,key);if(!items)return;
 if(!json_object_is_type(items,json_type_array))throw std::runtime_error("Invalid history array");
 for(size_t i=0;i<std::min(N,json_object_array_length(items));++i)out[i]=number(json_object_array_get_idx(items,i),std::numeric_limits<double>::quiet_NaN());
}
struct Packet{long long epoch=0;std::vector<V14HistorySample> rows;};
inline Packet parse(const std::string& text){
 std::unique_ptr<json_tokener,decltype(&json_tokener_free)> tokener(json_tokener_new(),json_tokener_free);
 auto* parsed=json_tokener_parse_ex(tokener.get(),text.data(),text.size());
 std::unique_ptr<json_object,decltype(&json_object_put)> root(parsed,json_object_put);
 if(json_tokener_get_error(tokener.get())!=json_tokener_success||!root)throw std::runtime_error("Invalid history response");
 auto* epoch=get(root.get(),"epoch");auto* rows=get(root.get(),"rows");
 if(!epoch||!rows||!json_object_is_type(rows,json_type_array))throw std::runtime_error("Incomplete history response");
 Packet result;result.epoch=json_object_get_int64(epoch);result.rows.reserve(json_object_array_length(rows));
 for(size_t i=0;i<json_object_array_length(rows);++i){
  auto* row=json_object_array_get_idx(rows,i);if(!get(row,"time"))throw std::runtime_error("History sample time missing");
  V14HistorySample sample;sample.time=number(get(row,"time"));sample.fold_front_deg=number(get(row,"fold_front_deg"));sample.water_mass_kg=number(get(row,"water_mass_kg"));
  array(row,"state",sample.state);array(row,"wrench",sample.wrench);array(row,"model_wrench",sample.model_wrench);array(row,"acceleration",sample.acceleration);array(row,"pump_flows_m3_s",sample.pump_flows_m3_s);
  sample.has_slosh=bool(get(row,"slosh"));if(sample.has_slosh)array(row,"slosh",sample.slosh);
  sample.has_vertical_force=bool(get(row,"vertical_disturbance_N"));sample.vertical_force_N=number(get(row,"vertical_disturbance_N"));result.rows.push_back(std::move(sample));
 }
 return result;
}
}
