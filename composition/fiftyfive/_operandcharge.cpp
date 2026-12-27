// Every root projects to the slice through the virtual midpoint. Check a
// potential on each entire component. Ignore missing guards and the stock cap.
#include "../fiftythree/loans.hpp"
#include <deque>

using namespace loans;

namespace {
// Five terms (live plus debt) suffice on these slices. Encode the exact
// ordered arrays, their lengths and a nonzero biased potential in 128 bits.
using Word = unsigned __int128;
constexpr Word fields = (Word{1} << 116) - 1;
Word key(const State &s) {
  assert(s.n + s.m <= 5);
  Word x = (s.n << 3) + s.m;
  for (int i = 0; i < s.n + s.m; i++) {
    assert(s.v[i] >= 0 && s.v[i] < (1 << 22));
    x |= Word(s.v[i]) << (6 + 22 * i);
  }
  return x;
}
State state(Word x) {
  State s;
  s.n = (x >> 3) & 7;
  s.m = x & 7;
  for (int i = 0; i < s.n + s.m; i++)
    s.v[i] = (x >> (6 + 22 * i)) & ((1 << 22) - 1);
  return s;
}
int potential(Word v) { return int(v >> 116) - 2048; }
struct Table {
  vector<Word> cells;
  size_t used = 0;
  Table() : cells(256) {}
  void clear() {
    cells.assign(256, 0);
    used = 0;
  }
  // Hashing chooses the starting bucket only. Compare the full keys.
  bool push(Word v, bool new_root = false) {
    if (3 * used >= 2 * cells.size()) {
      vector<Word> old(cells.size() * 2);
      old.swap(cells);
      used = 0;
      for (Word y : old)
        if (y)
          push(y);
    }
    const size_t mask = cells.size() - 1;
    Word x = v & fields;
    uint64_t h = uint64_t(x) + 0x9e3779b97f4a7c15ull * uint64_t(x >> 64);
    h = (h ^ (h >> 30)) * 0xbf58476d1ce4e5b9ull;
    h = (h ^ (h >> 27)) * 0x94d049bb133111ebull;
    size_t i = (h ^ (h >> 31)) & mask;
    while (cells[i]) {
      if ((cells[i] & fields) == x) {
        assert(new_root || cells[i] == v);
        return false;
      }
      i = (i + 1) & mask;
    }
    cells[i] = v;
    ++used;
    return true;
  }
};
} // namespace

int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  setup();
  // Permit opening independently of the unprojected next fixed call.
  seq[0] = {1, -1, 0, 0};
  int u;
  cin >> u;
  auto axis = [](int a, int b) {
    int h = (a ^ b) & (neg - 1);
    assert(h);
    return __builtin_ctz(h) / 7;
  };
  auto near = [&](int a, int r) {
    if (r == 0)
      return false;
    int b = join(u, a ^ neg);
    return b >= 0 && join(a, b) == u && axis(a, b) == r;
  };
  Table seen;
  int old = -1, previous = -1;
  int i, r, k;
  while (cin >> i >> r >> k) {
    assert(1 <= k && k < 16 && 0 <= r && r < 3);
    int p = seq[k].a, q = seq[k].n == 2 ? seq[k].b : -1;
    if (r != old || k != previous)
      seen.clear();
    old = r;
    previous = k;
    auto same = [&](int v) { return !(((v ^ u) >> (7 * r)) & 127); };
    State root;
    cin >> root.n >> root.m;
    assert(root.n + root.m <= 5);
    for (int j = 0; j < root.n + root.m; j++) {
      cin >> root.v[j];
      assert(same(root.v[j]));
    }
    assert(cin);
    // Reusing a potential allows an additive shift at a new root.
    if (!seen.push(key(root) | (Word{2048} << 116), true)) {
      continue;
    }
    deque<Word> todo{key(root) | (Word{2048} << 116)};
    int low = 0, high = 0, vertices = 0, arcs = 0, hits = 0;
    while (!todo.empty()) {
      Word v = todo.front();
      todo.pop_front();
      State s = state(v);
      ++vertices;
      s.branches(true, [&](State &t, Move z) {
        int x = z.n == 2 ? z.a : z.b, y = z.n == 2 ? z.b : z.c;
        // An already indebted or fixed operand cannot be returned
        // and subsequently consumed on a closed walk.
        if (!same(x) || !same(y) || x == p || x == q || y == p || y == q ||
            s.owes(x) || s.owes(y))
          return;
        ++arcs;
        int j = axis(x, y);
        int w = near(x, j) + near(y, j);
        hits += w;
        int val = potential(v) + (z.n == 2 ? w : -w);
        assert(val > -2048 && val < 2048);
        low = min(low, val);
        high = max(high, val);
        Word b = key(t) | (Word(val + 2048) << 116);
        if (seen.push(b))
          todo.push_back(b);
      });
    }
    cout << i << " " << r << " " << k << " " << vertices << " " << arcs << " "
         << hits << " " << low << " " << high << "\n";
  }
  assert(cin.eof());
}
