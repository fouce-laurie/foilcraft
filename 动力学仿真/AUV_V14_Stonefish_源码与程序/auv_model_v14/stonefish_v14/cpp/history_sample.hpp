#pragma once
#include <array>
#include <limits>
#include <cstdint>
#include <boost/property_tree/ptree.hpp>
// Every received sample keeps its original double values.
struct V14HistorySample {
 double time=0,fold_front_deg=0,water_mass_kg=0,vertical_force_N=0;bool has_vertical_force=false;
 std::array<double,14> state{};
 std::array<double,6> wrench{},model_wrench{},acceleration{};
 std::array<double,2> pump_flows_m3_s{};
 std::array<double,28> slosh{};bool has_slosh=false;
 V14HistorySample()=default;
 template<size_t N>static void read(const boost::property_tree::ptree& row,const char* name,std::array<double,N>& out){auto p=row.get_child_optional(name);if(!p)return;size_t i=0;for(const auto& v:*p){if(i==N)break;out[i++]=v.second.get_value<double>(std::numeric_limits<double>::quiet_NaN());}}
 explicit V14HistorySample(const boost::property_tree::ptree& row){time=row.get<double>("time");fold_front_deg=row.get<double>("fold_front_deg",0);water_mass_kg=row.get<double>("water_mass_kg",0);read(row,"state",state);read(row,"wrench",wrench);read(row,"model_wrench",model_wrench);read(row,"acceleration",acceleration);read(row,"pump_flows_m3_s",pump_flows_m3_s);has_vertical_force=bool(row.get_optional<double>("vertical_disturbance_N"));vertical_force_N=row.get<double>("vertical_disturbance_N",0);has_slosh=bool(row.get_child_optional("slosh"));if(has_slosh)read(row,"slosh",slosh);}
 void hash_into(uint64_t& hash)const{auto add=[&](const double* values,size_t count){auto* bytes=reinterpret_cast<const unsigned char*>(values);for(size_t i=0;i<count*sizeof(double);++i){hash^=bytes[i];hash*=1099511628211ULL;}};add(&time,1);add(&fold_front_deg,1);add(&water_mass_kg,1);add(state.data(),state.size());add(wrench.data(),wrench.size());add(model_wrench.data(),model_wrench.size());add(acceleration.data(),acceleration.size());add(pump_flows_m3_s.data(),pump_flows_m3_s.size());if(has_slosh)add(slosh.data(),slosh.size());if(has_vertical_force)add(&vertical_force_N,1);}
};
