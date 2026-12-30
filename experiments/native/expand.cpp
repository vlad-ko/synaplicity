#include "binding.hpp"
#include <string>

// Trusted, bounded research image. All payloads are already serialized by JS.
struct Row {
  std::vector<Word> refs;
  std::string body;
};
struct Store {
  Index index;
  std::vector<Row> rows;
  size_t payloadBytes=0;
  Store():index(0),rows(1) {}
};

// [count, parent, key, reference count, body bytes, references, padded body, ...]
// Prefix a subsequent image with zero (never a visible revision). Each
// published root remains immutable. A bad suffix must not consume any IDs.
static void appendImage(Store& store,const Input& in,size_t pos) {
  const size_t total=in.bytes/4;
  if(pos>=total) throw std::runtime_error("Short header");
  const Word n=in[pos++];
  const size_t start=store.rows.size();
  const size_t bytes=4*(total-pos);
  if(!n||n>65536-(start-1)||n>(total-pos)/5)
    throw std::runtime_error("Invalid count");
  if(bytes+store.payloadBytes+4>64*1024*1024) throw std::runtime_error("Image limit");
  auto& index=store.index;
  const Word used=index.used;
  try {
    store.rows.resize(start+n);
    index.roots.resize(start+n);
    index.nodes.resize(used+8*n+1);
    for(Word i=start;i<start+n;i++){
      if(total-pos<4) throw std::runtime_error("Short header");
      const Word parent=in[pos++],key=in[pos++],count=in[pos++],length=in[pos++];
      if(parent>=i||key>=256||count>256||count>total-pos||!length)
        throw std::runtime_error("Invalid record");
      auto& row=store.rows[i];
      for(Word j=0;j<count;j++) {
        Word ref=in[pos++];
        if(ref>=256||!index.get(parent,ref)) throw std::runtime_error("Invalid premise");
        row.refs.push_back(ref);
      }
      if(length>4*(total-pos)) throw std::runtime_error("Short body");
      row.body.assign(static_cast<const char*>(in.data)+4*pos,length);
      pos+=(size_t(length)+3)/4;
      index.append(i,parent,key,i);
    }
    if(pos!=total) throw std::runtime_error("Trailing bytes");
    store.payloadBytes+=bytes;
  } catch(...) {
    index.used=used;
    index.nodes.resize(used+1);
    index.roots.resize(start);
    store.rows.resize(start);
    throw;
  }
}

static void release(napi_env,void* data,void*) {delete static_cast<Store*>(data);}

static napi_value expand(napi_env env,napi_callback_info info) {
  Input in;
  if(!in.read(env,info)||in.bytes<8||in.bytes>64*1024*1024) return error(env,"Invalid request");
  auto& store=*static_cast<Store*>(in.context);
  const Word pin=in[0];
  try {
    if(!pin) {
      appendImage(store,in,1);
      return in.arg;
    }
    if(pin>=store.index.roots.size()||in.bytes>257*4) return error(env,"Invalid pin");
    std::array<bool,256> seen{};
    std::array<Word,256> refs{};
    size_t count=0;
    std::string out="[";
    auto append=[&](Word key)->const Row& {
      if(key>=256) throw std::runtime_error("Invalid key");
      const Word id=store.index.get(pin,key);
      if(!id) throw std::runtime_error("Missing record");
      const auto& row=store.rows[id];
      if(out.size()+row.body.size()+2>16*1024*1024) throw std::runtime_error("Result limit");
      if(out.size()>1) out+=',';
      out+=row.body;
      return row;
    };
    for(size_t i=1;i<in.bytes/4;i++){
      const auto& row=append(in[i]);
      for(Word key:row.refs) if(!seen[key]){
        seen[key]=true;
        refs[count++]=key;
      }
    }
    for(size_t i=0;i<count;i++) append(refs[i]);
    out+=']';
    napi_value result;
    if(napi_create_string_utf8(env,out.data(),out.size(),&result))
      return error(env,"Cannot return records");
    return result;
  } catch(const std::exception& ex) {return error(env,ex.what());}
}

static napi_value build(napi_env env,napi_callback_info info) {
  Input in;
  if(!in.read(env,info)||in.bytes>64*1024*1024) return error(env,"Invalid image");
  try {
    auto store=std::make_unique<Store>();
    appendImage(*store,in,0);
    napi_value fn;
    if(napi_create_function(env,"expand",6,expand,store.get(),&fn) ||
       napi_add_finalizer(env,fn,store.get(),release,nullptr,nullptr))
      return error(env,"Cannot bind records");
    store.release();
    return fn;
  } catch(const std::exception& ex) {return error(env,ex.what());}
}
extern "C" napi_value napi_register_module_v1(napi_env env,napi_value) {
  napi_value fn;
  if(napi_create_function(env,"build",5,build,nullptr,&fn)) return error(env,"Cannot bind builder");
  return fn;
}
