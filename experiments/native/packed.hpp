#pragma once
#include <array>
#include <vector>
#include <cstdint>

using Word = std::uint32_t;
using Pair = std::array<Word,2>;
struct Index {
  std::vector<Pair> nodes;
  std::vector<Word> roots;
  Word used=0;
  explicit Index(Word edits):nodes(1+8*edits),roots(1+edits) {}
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

