// Blind continuation. Decode a physical name by mixed-radix insertions.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <iostream>
#include <numeric>
#include <string>
#include <unordered_set>
#include <vector>
using namespace std;
namespace {
int n, w;
unsigned low;
array<unsigned, 11> states;
struct Tree {
  int root = 0;
  struct Vertex {
    int a = -1, b = -1, count = 1;
  };
  array<Vertex, 20> cells{};
  int insert(int v, int bit, int k) {
    if (k == 0) {
      cells[n + bit - 1] = {v, bit, cells[v].count + 2};
      return n + bit - 1;
    }
    auto &c = cells[v];
    c.count += 2;
    int x = cells[c.a].count;
    if (k <= x) {
      auto a = insert(c.a, bit, k - 1);
      c.a = c.b;
      c.b = a;
    } else
      c.b = insert(c.b, bit, k - x - 1);
    return v;
  }
  void decode(int bit, int id) {
    if (bit == 0) {
      assert(!id);
      return;
    }
    int q = 2 * bit - 1;
    decode(bit - 1, id / q);
    root = insert(root, bit, id % q);
  }
  unsigned cost = 0;
  unsigned join(unsigned x, unsigned y) {
    unsigned common = x & y;
    unsigned hole = low & ~(common | (common >> w));
    cost += popcount(hole);
    return common | ((hole | (hole << w)) & (x | y));
  }
  unsigned visit(int i) {
    if (i < n)
      return states[i];
    auto c = cells[i];
    unsigned a = visit(c.a), b = visit(c.b);
    return join(a, b);
  }
  int price(int id) {
    decode(n - 1, id);
    join(states[n], visit(root));
    return cost;
  }
};
} // namespace
int main() {
  int start, first, refund, head;
  cin >> n >> w >> start >> first >> refund >> head;
  assert(cin && n <= 10 && w <= 10);
  low = (1 << w) - 1;
  int volume = 1;
  for (int j = 1; j < n; j++)
    volume *= 2 * j - 1;
  for (int j = 0; j <= n; j++) {
    string s;
    cin >> s;
    assert(int(s.size()) == w);
    for (int k = 0; k < w; k++)
      states[j] |= 1u << (k + (s[k] == '2' ? w : 0));
  }
  unordered_set<int> paid = {start};
  int best = Tree{}.price(start), champion = start, supplied = 0;
  vector<int> answer{start};
  cout << "initial " << best << "\n";
  auto offer = [&](int id) {
    assert(id >= 0 && id < volume && paid.count(id));
    int price = Tree{}.price(id);
    if (price < best) {
      best = price;
      champion = id;
      answer.clear();
      cout << "changed " << supplied + 1 << " " << price << " " << id << "\n";
    }
    if (price == best)
      answer.push_back(id);
    if (supplied < first)
      cout << "price " << id << " " << price << "\n";
    ++supplied;
  };
  int id;
  for (int j = 0; j < head; j++) {
    cin >> id;
    assert(cin && paid.insert(id).second);
    if (supplied < refund)
      offer(id);
  }
  assert(gcd(65537, volume) == 1);
  // A full permutation beyond the two evaluated neighborhoods.
  for (int j = 0; j < volume && supplied < refund; j++) {
    id = (65537LL * j + 117) % volume;
    if (paid.insert(id).second)
      offer(id);
  }
  assert(supplied == min(volume - 1, refund));
  cout << "answer " << supplied << " " << champion << " " << best;
  for (int k : answer)
    cout << " " << k;
  cout << "\n";
}
