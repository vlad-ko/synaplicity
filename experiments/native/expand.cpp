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
  explicit Store(Word count):index(count),rows(count+1) {}
};

static void release(napi_env,void* data,void*) {delete static_cast<Store*>(data);}

static napi_value expand(napi_env env,napi_callback_info info) {
  Input in;
  if(!in.read(env,info)||in.bytes<8||in.bytes>257*4) return error(env,"Invalid request");
  const auto& store=*static_cast<const Store*>(in.context);
  const Word pin=in[0];
  if(!pin||pin>=store.index.roots.size()) return error(env,"Invalid pin");
  try {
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
  const size_t total=in.bytes/4;
  const Word n=in[0];
  if(!n||n>65536||n>(total-1)/5) return error(env,"Invalid count");
  try {
    auto store=std::make_unique<Store>(n);
    size_t pos=1;
    for(Word i=1;i<=n;i++){
      if(total-pos<4) return error(env,"Short header");
      const Word parent=in[pos++],key=in[pos++],count=in[pos++],bytes=in[pos++];
      if(parent>=i||key>=256||count>256||count>total-pos||!bytes)
        return error(env,"Invalid record");
      auto& row=store->rows[i];
      for(Word j=0;j<count;j++) {
        Word ref=in[pos++];
        if(ref>=256||!store->index.get(parent,ref)) return error(env,"Invalid premise");
        row.refs.push_back(ref);
      }
      if(bytes>4*(total-pos)) return error(env,"Short body");
      row.body.assign(static_cast<const char*>(in.data)+4*pos,bytes);
      pos+=(size_t(bytes)+3)/4;
      store->index.append(i,parent,key,i);
    }
    if(pos!=total) return error(env,"Trailing bytes");
    napi_value fn;
    if(napi_create_function(env,"expand",6,expand,store.get(),&fn) ||
       napi_add_finalizer(env,fn,store.get(),release,nullptr,nullptr))
      return error(env,"Cannot bind records");
    store.release();
    return fn;
  } catch(const std::exception&) {return error(env,"Cannot build records");}
}
extern "C" napi_value napi_register_module_v1(napi_env env,napi_value) {
  napi_value fn;
  if(napi_create_function(env,"build",5,build,nullptr,&fn)) return error(env,"Cannot bind builder");
  return fn;
}
