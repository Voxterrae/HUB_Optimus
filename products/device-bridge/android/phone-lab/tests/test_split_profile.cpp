#include "../native/profile_frame.hpp"
#include <cassert>
#include <iostream>
int main(){
 assert(allowed_split(4,4));assert(allowed_split(6,4));assert(allowed_split(6,6));assert(allowed_split(8,4));assert(allowed_split(8,8));assert(allowed_split(1,1));
 assert(!allowed_split(4,8));assert(!allowed_split(5,4));assert(!allowed_split(0,4));assert(!allowed_split(-1,4));assert(!allowed_split(9,8));assert(!allowed_split(2,2));
 std::cout<<"12/12 native split allowlist cases PASS\n";
}
