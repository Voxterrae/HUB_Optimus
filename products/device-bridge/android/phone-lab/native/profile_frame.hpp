#pragma once
#include <cstdint>
#include <stdexcept>
#include <string>
inline std::string profile_prompt(std::string rendered,int kind){
 const std::string suffix="<|im_start|>assistant\n";
 if(rendered.size()<suffix.size()||rendered.compare(rendered.size()-suffix.size(),suffix.size(),suffix)!=0)
  throw std::runtime_error("Plantilla ChatML inesperada");
 if(kind==0)return rendered; // Instruct 2507, authentic non-thinking generation suffix.
 if(kind==1)return rendered+"<think>\n"; // Thinking 2507, authentic open reasoning suffix.
 throw std::runtime_error("Perfil de modelo no permitido");
}
inline bool allowed_threads(int n){return n==1||n==2||n==4||n==6||n==8;}
inline bool allowed_split(int b,int g){return (b==1&&g==1)||(b==4&&g==4)||(b==6&&(g==4||g==6))||(b==8&&(g==4||g==8));}
struct RunMetrics {uint32_t prompt_tokens, generated_tokens, load_ms, prepare_ms, prefill_ms, generation_ms,total_ms;};
inline void append_be32(std::string&s,uint32_t v){
 for(int i=24;i>=0;i-=8)s.push_back(static_cast<char>((v>>i)&0xff));
}
inline std::string metrics_frame(const std::string&output,bool eog,const RunMetrics&m){
 std::string s(1,eog?'\0':'\1');
 for(uint32_t v:{m.prompt_tokens,m.generated_tokens,m.load_ms,m.prepare_ms,m.prefill_ms,m.generation_ms,m.total_ms})append_be32(s,v);
 s+=output;
 return s;
}
