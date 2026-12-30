#include "binding.hpp"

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
