#include "../native/profile_frame.hpp"
#include <cassert>
#include <iostream>
int main(){
 const std::string p="<|im_start|>assistant\n";
 assert(profile_prompt(p,0)==p);
 assert(profile_prompt(p,1)==p+"<think>\n");
 bool reject=false;try{profile_prompt("bad",0);}catch(...){reject=true;}assert(reject);
 reject=false;try{profile_prompt(p,2);}catch(...){reject=true;}assert(reject);
 assert(allowed_threads(1)&&allowed_threads(2)&&allowed_threads(4)&&!allowed_threads(0)&&allowed_threads(6)&&allowed_threads(8)&&!allowed_threads(3)&&!allowed_threads(9));
 RunMetrics m{72,2,100,10,200,30,340};
 auto a=metrics_frame("42",true,m);
 assert(a.size()==31&&a[0]==0&&a.substr(29)=="42");
 assert(static_cast<unsigned char>(a[4])==72&&static_cast<unsigned char>(a[8])==2&&static_cast<unsigned char>(a[27])==1&&static_cast<unsigned char>(a[28])==84);
 auto b=metrics_frame("partial",false,m);assert(b[0]==1&&b.substr(29)=="partial");
 std::cout<<"8/8 profile-frame host cases passed\n";
}
