#pragma once
#include <stdexcept>
#include <string>

// This exact Qwen3 GGUF has ChatML roles and opens a think block.
// Explicitly close an empty block, matching Qwen3 non-thinking formatting.
// The legacy C template helper is not a full Jinja evaluator.
inline std::string direct_response_prompt(std::string rendered) {
 const std::string suffix="<|im_start|>assistant\n";
 if(rendered.size()<suffix.size() || rendered.compare(rendered.size()-suffix.size(),suffix.size(),suffix)!=0)
  throw std::runtime_error("Plantilla ChatML inesperada");
 return rendered+"<think>\n\n</think>\n\n";
}
inline std::string frame_response(const std::string& output,bool reached_eog){
 // Private JNI frame: byte zero is end reason: 0=EOG, 1=token limit.
 return std::string(1,reached_eog?'\0':'\1')+output;
}
