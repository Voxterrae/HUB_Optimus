// Adapted from llama.cpp examples/simple/simple.cpp at b13545 (MIT, included).
// No shell, external services, or model shipped. One bounded CPU generation.
#include "llama.h"
#include "profile_frame.hpp"
#include <jni.h>
#include <algorithm>
#include <atomic>
#include <chrono>
#include <mutex>
#include <memory>
#include <stdexcept>
#include <string>
#include <vector>
#include <limits>
#include <cstdint>
#include <unistd.h>

namespace {
std::atomic<int64_t> cancelled_through{0};
std::mutex engine;
std::once_flag init_once;
using Clock=std::chrono::steady_clock;
struct Job { int64_t id; Clock::time_point deadline; };
bool aborted(void *data){
 const auto *j=static_cast<Job*>(data);
 return cancelled_through.load(std::memory_order_relaxed)>=j->id || Clock::now()>=j->deadline;
}
bool progress(float,void *data){return !aborted(data);}
void guard(Job&j){if(aborted(&j))throw std::runtime_error("Cancelado o límite de tiempo");}
void fill(llama_batch_ext *batch,const llama_token *tokens,int32_t count,llama_pos start){
 llama_batch_ext_clear(batch);
 for(int32_t i=0;i<count;i++){
  const int32_t idx=llama_batch_ext_add_token(batch,0,tokens[i]);
  if(idx<0)throw std::runtime_error("Batch no disponible");
  const llama_pos pos=start+i;
  if(!llama_batch_ext_set_pos(batch,idx,&pos))throw std::runtime_error("Posición inválida");
 }
 if(!llama_batch_ext_set_output_logits(batch,count-1,true))throw std::runtime_error("Logits no disponibles");
}
std::string infer(const std::string&path,const std::string&prompt,Job&job,int kind,int batchThreads,int genThreads){
 std::unique_lock<std::mutex> busy(engine,std::try_to_lock);
 if(!busy.owns_lock())throw std::runtime_error("Motor ocupado");
 guard(job);
 const long online=sysconf(_SC_NPROCESSORS_ONLN);
 if((kind!=0&&kind!=1)||!allowed_threads(batchThreads)||!allowed_threads(genThreads)||online<std::max(batchThreads,genThreads))throw std::runtime_error("Perfil no permitido");
 auto started=Clock::now();
 std::call_once(init_once,[]{llama_log_set([](ggml_log_level,const char*,void*){},nullptr);llama_backend_init();});
 auto mp=llama_model_default_params();
 mp.n_gpu_layers=0;mp.progress_callback=progress;mp.progress_callback_user_data=&job;
 std::unique_ptr<llama_model,decltype(&llama_model_free)> model(llama_model_load_from_file(path.c_str(),mp),llama_model_free);
 guard(job);
 auto loaded=Clock::now();
 if(!model || llama_model_has_encoder(model.get()))throw std::runtime_error("Modelo no compatible");
 auto vocab=llama_model_get_vocab(model.get());
 if(!vocab)throw std::runtime_error("Vocabulario no disponible");
 const char *tmpl=llama_model_chat_template(model.get(),nullptr);
 if(!tmpl)throw std::runtime_error("Plantilla de chat no disponible");
 const std::string sys="Eres un asistente local de laboratorio. Responde breve y claramente; no dispones de herramientas, red ni acceso al dispositivo. Si faltan evidencias, dilo.";
 const std::string user=prompt;
 const llama_chat_message msgs[]={{"system",sys.c_str()},{"user",user.c_str()}};
 std::vector<char> rendered(8192);
 int32_t len=llama_chat_apply_template("chatml",msgs,2,true,rendered.data(),static_cast<int32_t>(rendered.size()));
 if(len<=0 || len>=static_cast<int32_t>(rendered.size()))throw std::runtime_error("Plantilla no compatible");
 const std::string expected="<|im_start|>system\n"+sys+"<|im_end|>\n<|im_start|>user\n"+user+"<|im_end|>\n<|im_start|>assistant\n";
 const std::string rendered_prompt(rendered.data(),static_cast<size_t>(len));
 if(rendered_prompt!=expected)throw std::runtime_error("Plantilla no coincide");
 const std::string final_prompt=profile_prompt(rendered_prompt,kind);
 int32_t count=llama_tokenize(vocab,final_prompt.data(),static_cast<int32_t>(final_prompt.size()),nullptr,0,true,true);
 if(count>=0||count==std::numeric_limits<int32_t>::min()||-count>512)throw std::runtime_error("Prompt supera límite");
 std::vector<llama_token> tokens(static_cast<size_t>(-count));
 count=llama_tokenize(vocab,final_prompt.data(),static_cast<int32_t>(final_prompt.size()),tokens.data(),static_cast<int32_t>(tokens.size()),true,true);
 if(count<=0||count>512)throw std::runtime_error("Tokenización fallida");
 auto cp=llama_context_default_params();
 cp.n_ctx=1024;cp.n_batch=512;cp.n_ubatch=64;cp.n_threads=genThreads;cp.n_threads_batch=batchThreads;
 cp.offload_kqv=false;cp.op_offload=false;cp.abort_callback=aborted;cp.abort_callback_data=&job;
 std::unique_ptr<llama_context,decltype(&llama_free)> ctx(llama_init_from_model(model.get(),cp),llama_free);
 guard(job);if(!ctx)throw std::runtime_error("Contexto no disponible");
 if(llama_n_threads(ctx.get())!=genThreads||llama_n_threads_batch(ctx.get())!=batchThreads)throw std::runtime_error("Hilos no coinciden");
 std::unique_ptr<llama_batch_ext,decltype(&llama_batch_ext_free)> batch(llama_batch_ext_init(ctx.get()),llama_batch_ext_free);
 auto sp=llama_sampler_chain_default_params();
 std::unique_ptr<llama_sampler,decltype(&llama_sampler_free)> sampler(llama_sampler_chain_init(sp),llama_sampler_free);
 if(!batch||!sampler)throw std::runtime_error("Motor sin memoria");
 llama_sampler_chain_add(sampler.get(),llama_sampler_init_greedy());
 fill(batch.get(),tokens.data(),count,0);
 auto prefill=Clock::now();
 if(llama_process(ctx.get(),LLAMA_PROCESS_TYPE_DECODE,batch.get())!=0){guard(job);throw std::runtime_error("Prefill fallido");}
 auto generation=Clock::now();
 uint32_t generated=0;
 std::string out; int pos=count; bool reached_eog=false;
 for(int i=0;i<64;i++){
  guard(job);
  llama_token t=llama_sampler_sample(sampler.get(),ctx.get(),-1);
  if(llama_vocab_is_eog(vocab,t)){reached_eog=true;break;}
  char piece[1024];int n=llama_token_to_piece(vocab,t,piece,sizeof(piece),0,true);
  if(n<0||out.size()+static_cast<size_t>(n)>16384)throw std::runtime_error("Salida fuera de límite");
  out.append(piece,static_cast<size_t>(n));++generated;
  if(i==63)break;
  fill(batch.get(),&t,1,pos++);
  if(llama_process(ctx.get(),LLAMA_PROCESS_TYPE_DECODE,batch.get())!=0){guard(job);throw std::runtime_error("Decodificación fallida");}
 }
 guard(job);
 auto ended=Clock::now();
 const auto ms=[](Clock::time_point a,Clock::time_point b){return static_cast<uint32_t>(std::chrono::duration_cast<std::chrono::milliseconds>(b-a).count());};
 RunMetrics m{static_cast<uint32_t>(count),generated,ms(started,loaded),ms(loaded,prefill),ms(prefill,generation),ms(generation,ended),ms(started,ended)};
 return metrics_frame(out,reached_eog,m);
}
void fail(JNIEnv*env,const char*message){
 auto cls=env->FindClass("java/lang/IllegalStateException");
 if(cls)env->ThrowNew(cls,message);
}
}
static jbyteArray invoke(JNIEnv*env,jlong id,jstring path,jbyteArray input,jint kind,jint batchThreads,jint genThreads,jlong remainingMs){
 if(id<=0||!path||!input||remainingMs<=0||(kind!=0&&kind!=1)||!allowed_threads(batchThreads)||!allowed_threads(genThreads)){fail(env,"Entrada inválida");return nullptr;}
 int n=env->GetArrayLength(input);
 if(n<1||n>2048){fail(env,"Pregunta fuera de límite");return nullptr;}
 const char*p=env->GetStringUTFChars(path,nullptr);
 if(!p)return nullptr;
 std::string modelpath(p);env->ReleaseStringUTFChars(path,p);
 std::string prompt(static_cast<size_t>(n),'\0');
 env->GetByteArrayRegion(input,0,n,reinterpret_cast<jbyte*>(prompt.data()));
 if(env->ExceptionCheck())return nullptr;
 Job job{static_cast<int64_t>(id),Clock::now()+std::min(std::chrono::milliseconds(remainingMs),std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::seconds(120)))};
 try{
  std::string out=infer(modelpath,prompt,job,kind,batchThreads,genThreads);
  auto bytes=env->NewByteArray(static_cast<jsize>(out.size()));
  if(bytes && !out.empty()) env->SetByteArrayRegion(bytes,0,static_cast<jsize>(out.size()),reinterpret_cast<const jbyte*>(out.data()));
  return bytes;
 }catch(const std::exception&){fail(env,"Inferencia no completada: cancelada, temperatura, tiempo, memoria o formato");return nullptr;}
 catch(...){fail(env,"Motor nativo no completado");return nullptr;}
}
extern "C" JNIEXPORT jbyteArray JNICALL
Java_org_voxterrae_optimus_phone_lab_CommanderActivity_nativeRun(JNIEnv*env,jclass,jlong id,jstring path,jbyteArray input,jint kind,jint threads){
 return invoke(env,id,path,input,kind,threads,threads,120000);
}
extern "C" JNIEXPORT jbyteArray JNICALL
Java_org_voxterrae_optimus_phone_lab_CommanderActivity_nativeBenchmarkRun(JNIEnv*env,jclass,jlong id,jstring path,jbyteArray input,jint batchThreads,jint genThreads,jboolean highOptIn,jlong remainingMs){
 if(!allowed_split(batchThreads,genThreads)||(std::max(batchThreads,genThreads)>4&&highOptIn!=JNI_TRUE)){
  fail(env,"Perfil LAB no autorizado");return nullptr;
 }
 return invoke(env,id,path,input,0,batchThreads,genThreads,remainingMs);
}
extern "C" JNIEXPORT void JNICALL
Java_org_voxterrae_optimus_phone_lab_CommanderActivity_nativeCancel(JNIEnv*,jclass,jlong id){
 int64_t seen=cancelled_through.load();
 while(seen<id && !cancelled_through.compare_exchange_weak(seen,id)){}
}
