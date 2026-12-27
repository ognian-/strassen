// Universal transcript DAG on the full five-digit cube.
// Compute minimum tree size and minimum truthful path sum independently at
// every cap.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <utility>
#include <vector>
using namespace std;
using mask = uint32_t;
using Cost = array<int, 12>;
constexpr int bad = 10000;
struct Node {
  mask possible;
  int population, height;
  vector<pair<int, int>> cuts;
  Cost nodes, reads;
};
vector<Node> graph;
map<pair<mask, mask>, int> index_of;
array<mask, 5> ones;

int build(mask a, mask b) {
  assert(!(a & b));
  if (auto it = index_of.find({a, b}); it != index_of.end())
    return it->second;
  Node s{a | b, __builtin_popcount(a), 0, {}, {}, {}};
  for (mask p : ones) {
    if (!(p & s.possible) || !(~p & s.possible))
      continue;
    int x = build(a & ~p, (b & ~p) | (a & p));
    int y = build(a & p, (b & p) | (a & ~p));
    s.cuts.emplace_back(x, y);
    s.height = max(s.height, 1 + max(graph[x].height, graph[y].height));
  }
  assert(s.height <= 11);
  int i = graph.size();
  graph.push_back(s);
  return index_of[{a, b}] = i;
}

void price(mask f, bool reliable, int last) {
  for (int i = 0; i <= last; ++i) {
    Node &s = graph[i];
    if (!(f & s.possible) || !(~f & s.possible)) {
      s.nodes.fill(0);
      s.reads.fill(0);
      continue;
    }
    s.nodes.fill(bad);
    s.reads.fill(bad);
    int population = reliable ? __builtin_popcount(s.possible) : s.population;
    for (auto [left, right] : s.cuts) {
      const auto &u = graph[left], &v = graph[right];
      for (int t = 1; t <= s.height; ++t) {
        s.nodes[t] = min(s.nodes[t], 1 + u.nodes[t - 1] + v.nodes[t - 1]);
        s.reads[t] =
            min(s.reads[t], population + u.reads[t - 1] + v.reads[t - 1]);
      }
    }
    for (int t = s.height + 1; t <= 11; ++t) {
      s.nodes[t] = s.nodes[s.height];
      s.reads[t] = s.reads[s.height];
    }
  }
  const auto &u = graph[last];
  assert(u.nodes[11] < bad && u.reads[11] < bad);
  for (int t = 1; t <= u.height; ++t) {
    if (u.nodes[t] < u.nodes[t - 1] || u.reads[t] < u.reads[t - 1])
      cout << " " << t << " " << u.nodes[t] << " " << u.reads[t];
  }
}

int main() {
  for (int i = 0; i < 32; ++i)
    for (int j = 0; j < 5; ++j)
      if (i & (1 << j))
        ones[j] |= mask(1) << i;
  int reliable = build(0, ~mask(0));
  int transient = build(~mask(0), 0);
  cout << reliable + 1 << " " << graph.size() << "\n";
  mask f;
  while (cin >> f) {
    price(f, true, reliable);
    cout << " |";
    price(f, false, transient);
    cout << "\n";
  }
}
