#include "../native/direct_response.hpp"
#include <cassert>
#include <iostream>
int main(){
 const std::string prompt="<|im_start|>user\n7 por 6 /no_think<|im_end|>\n<|im_start|>assistant\n";
 assert(direct_response_prompt(prompt)==prompt+"<think>\n\n</think>\n\n");
 bool rejected=false;try{direct_response_prompt("bad template");}catch(const std::runtime_error&){rejected=true;}assert(rejected);
 const auto eog=frame_response("42",true);
 const auto limit=frame_response("42",false);
 assert(eog.size()==3&&eog[0]==0&&eog.substr(1)=="42");
 assert(limit.size()==3&&limit[0]==1&&limit.substr(1)=="42");
 assert(frame_response("",true).size()==1);
 std::cout<<"5/5 native response contract cases passed\n";
}
