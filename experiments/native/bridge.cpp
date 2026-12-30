// Linux research binding. Prefer the installed Node headers when available.
#include "packed.hpp"
#include <cstring>
#include <memory>
#include <stdexcept>
#if __has_include(<node_api.h>)
#include <node_api.h>
#else
// Minimal C ABI declarations for runtime-only Node distributions.
using napi_env=struct napi_env__*;
using napi_value=struct napi_value__*;
using napi_callback_info=struct napi_callback_info__*;
using Callback=napi_value(*)(napi_env,napi_callback_info);
extern "C" {
int napi_get_cb_info(napi_env,napi_callback_info,size_t*,napi_value*,napi_value*,void**);
int napi_get_arraybuffer_info(napi_env,napi_value,void**,size_t*);
int napi_create_arraybuffer(napi_env,size_t,void**,napi_value*);
int napi_create_function(napi_env,const char*,size_t,Callback,void*,napi_value*);
int napi_add_finalizer(napi_env,napi_value,void*,void(*)(napi_env,void*,void*),void*,void*);
int napi_throw_error(napi_env,const char*,const char*);
}
#endif

static napi_value error(napi_env env,const char* message) {
  napi_throw_error(env,nullptr,message);
  return nullptr;
}
struct Input {
  napi_value arg=nullptr;
  void* data=nullptr;
  void* context=nullptr;
  size_t bytes=0;
  bool read(napi_env env,napi_callback_info info) {
    size_t argc=1;
    return !napi_get_cb_info(env,info,&argc,&arg,nullptr,&context) && argc==1 &&
      !napi_get_arraybuffer_info(env,arg,&data,&bytes) && data && bytes && bytes%4==0;
  }
  Word operator[](size_t i) const {
    Word value;
    std::memcpy(&value,static_cast<const char*>(data)+4*i,4);
    return value;
  }
};

template<bool reuse> static napi_value lookup(napi_env env,napi_callback_info info) {
  Input in;
  if(!in.read(env,info)||in.bytes%8||in.bytes>8*1024*1024)
    return error(env,"Expected pin and key pairs");
  const auto& index=*static_cast<const Index*>(in.context);
  void* output=in.data;
  napi_value result=in.arg;
  if(!reuse && napi_create_arraybuffer(env,in.bytes/2,&output,&result))
    return error(env,"Result allocation failed");
  // With reuse, compact the output into the first half after reading each pair.
  for(size_t i=0;i<in.bytes/8;i++) {
    Word pin=in[2*i],key=in[2*i+1];
    if(pin>=index.roots.size()||key>=256) return error(env,"Invalid lookup");
    const Word value=index.get(pin,key);
    std::memcpy(static_cast<char*>(output)+4*i,&value,4);
  }
  return result;
}
static void release(napi_env,void* data,void*) {delete static_cast<Index*>(data);}

template<bool reuse> static napi_value build(napi_env env,napi_callback_info info) {
  Input in;
  if(!in.read(env,info)||in.bytes%12||in.bytes>12*1024*1024)
    return error(env,"Expected parent, key and value triples");
  try {
    auto index=std::make_unique<Index>(in.bytes/12);
    for(Word i=0;i<in.bytes/12;i++) {
      Word parent=in[3*i],key=in[3*i+1];
      if(parent>i||key>=256) return error(env,"Invalid edit");
      index->append(i+1,parent,key,in[3*i+2]);
    }
    napi_value fn;
    if(napi_create_function(env,"lookup",6,lookup<reuse>,index.get(),&fn) ||
       napi_add_finalizer(env,fn,index.get(),release,nullptr,nullptr))
      return error(env,"Cannot bind index");
    index.release();
    return fn;
  } catch(const std::exception&) {return error(env,"Cannot allocate index");}
}
extern "C" napi_value napi_register_module_v1(napi_env env,napi_value) {
  napi_value fn;
#ifdef REUSE_PAIRS
  constexpr auto builder=build<true>;
#else
  constexpr auto builder=build<false>;
#endif
  if(napi_create_function(env,"build",5,builder,nullptr,&fn)) return error(env,"Cannot bind builder");
  return fn;
}
