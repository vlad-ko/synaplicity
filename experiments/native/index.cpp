// Fixed-size research kernel. The harness supplies little-endian u32 rows.
// Each edit copies eight two-way nodes. The last edge holds the value.
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>

using Word = std::uint32_t;
using Pair = std::array<Word,2>;
using Clock = std::chrono::steady_clock;
constexpr Word keys=256, edits=keys+32*1024, probes=65536;

struct Index {
  std::vector<Pair> nodes;
  std::vector<Word> roots;
  Word used=0;
  Index():nodes(1+8*edits),roots(1+edits) {}
  void append(Word revision, Word parent, Word key, Word value) {
    Word old=roots[parent];
    roots[revision]=used+1;
    for(int bit=7;bit>=0;--bit) {
      const Word side=(key>>bit)&1;
      nodes[++used]=nodes[old];
      old=nodes[old][side];
      nodes[used][side]=bit ? used+1 : value;
    }
  }
  Word get(Word pin, Word key) const {
    Word n=roots[pin];
    for(int bit=7;bit>=0;--bit) n=nodes[n][(key>>bit)&1];
    return n;
  }
};

template<class T> void output(std::ofstream& out,const std::vector<T>& v) {
  out.write(reinterpret_cast<const char*>(v.data()),v.size()*sizeof(T));
  if(!out) throw std::runtime_error("write failed");
}
int main() {
  static_assert(sizeof(Pair)==8);
  std::ifstream in("trace.bin",std::ios::binary);
  std::vector<std::array<Word,3>> changes(edits);
  std::vector<Pair> queries(probes);
  static_assert(sizeof(changes[0])==12);
  in.read(reinterpret_cast<char*>(changes.data()),edits*12);
  in.read(reinterpret_cast<char*>(queries.data()),probes*8);
  if(!in) return 1;
  for(Word i=0;i<edits;i++) if(changes[i][0]>i || changes[i][1]>=keys) return 2;
  for(auto [pin,key]:queries) if(pin>edits || key>=keys) return 3;
  std::vector<Word> answers(probes);
  const auto start=Clock::now();
  Index index;
  for(Word i=0;i<edits;i++) {
    auto [parent,key,value]=changes[i];
    index.append(i+1,parent,key,value);
  }
  auto elapsed=[](auto t){return std::chrono::duration<double,std::milli>(Clock::now()-t).count();};
  std::cout<<elapsed(start);
  for(int run=0;run<14;run++) {
    const auto t=Clock::now();
    for(Word i=0;i<probes;i++) answers[i]=index.get(queries[i][0],queries[i][1]);
    const double ms=elapsed(t);
    // Observe every batch outside the timed region.
    Word sum=0;
    for(auto value:answers) sum+=value;
    std::cout<<' '<<ms<<' '<<sum;
  }
  std::ofstream out("index.bin",std::ios::binary);
  output(out,index.roots);
  output(out,index.nodes);
  output(out,answers);
}
