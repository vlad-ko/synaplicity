#pragma once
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
int napi_create_string_utf8(napi_env,const char*,size_t,napi_value*);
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

