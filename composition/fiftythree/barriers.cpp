// Feasibility of a sequence of physical transitions on the 48-edge graph.
// All prefix loads and increments are supplied from the local mask calculation.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <iostream>
#include <unordered_set>
#include <vector>

using Key = std::uint64_t;
struct Edge {
  int a, b, c;
};
struct Step {
  int next, id;
};
int price[2][8], delta[8][8][3], visited[50], phase[32];
std::array<Edge, 48> edges;
std::unordered_set<Key> dead;
std::vector<int> order;
int limit;

bool walk(Key done, int height) {
  if (std::popcount(done) == 48)
    return true;
  // Translating the square by one point translates every port with it
  // and commutes with the four affine permutations modulo two.
  Key key = done;
  for (int i = 0; i < 2; ++i) {
    done = ((done & 0xFFFFFF) << 24) | (done >> 24);
    Key swap =
        ((done & 0x000FFF000FFFULL) << 12) | ((done & 0xFFF000FFF000ULL) >> 12);
    key = std::min({key, done, swap});
  }
  if (!dead.insert(key).second)
    return false;
  ++visited[std::popcount(done)];
  std::array<Step, 48> cand;
  int count = 0;
  for (Key f = ((1ULL << 48) - 1) ^ done; f; f &= f - 1) {
    int i = std::countr_zero(f);
    auto [a, b, c] = edges[i];
    int p = phase[a], q = phase[b];
    if (height + delta[p][q][c] > limit)
      continue;
    int next = height - price[0][p] - price[1][q] + price[0][p | (1 << c)] +
               price[1][q | (1 << c)];
    if (next <= limit)
      cand[count++] = {next, i};
  }
  std::sort(cand.begin(), cand.begin() + count, [](auto x, auto y) {
    return x.next == y.next ? x.id < y.id : x.next < y.next;
  });
  for (int k = 0; k < count; ++k) {
    int i = cand[k].id;
    auto [a, b, c] = edges[i];
    phase[a] ^= 1 << c;
    phase[b] ^= 1 << c;
    if (walk(done | (1ULL << i), cand[k].next)) {
      order.push_back(i);
      return true;
    }
    phase[a] ^= 1 << c;
    phase[b] ^= 1 << c;
  }
  return false;
}
int main() {
  for (auto &row : price)
    for (int &x : row)
      std::cin >> x;
  for (auto &e : edges)
    std::cin >> e.a >> e.b >> e.c;
  for (auto &v : delta)
    for (auto &r : v)
      for (int &x : r)
        std::cin >> x;
  int start;
  if (!(std::cin >> start))
    return 1;
  for (limit = start; limit <= 64; ++limit) {
    std::fill_n(visited, 50, 0);
    bool yes = walk(0, 0);
    std::cout << limit << " " << yes << " " << dead.size();
    for (int i = 0; i < 48; ++i)
      std::cout << " " << visited[i];
    std::cout << std::endl;
    if (yes) {
      for (auto i = order.rbegin(); i != order.rend(); ++i)
        std::cout << *i << " ";
      std::cout << std::endl;
      break;
    }
    dead.clear();
  }
}
