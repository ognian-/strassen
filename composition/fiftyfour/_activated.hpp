// Terminal stages of the same exchange. Pay the automaton bound once,
// then compare all methods where an answer can actually be nonempty.
#include "_gradual.hpp"

namespace {
[[gnu::noinline]] bool knownAbsent(int r, int lo) { return r < lo; }
struct Arrival {
  int alphabet, start, peak;
  vector<uint8_t> level;
  ns fee;
  void make(const Solver &s) {
    auto t = Clock::now();
    alphabet = s.n;
    assert(s.n < 65535);
    level.assign(s.n, 255);
    {
      vector<uint16_t> visit;
      visit.reserve(s.n);
      for (int k = 0; k < s.n; k++)
        if (s.delta[k]) {
          level[k] = 0;
          visit.push_back(k);
        }
      for (int head = 0; head < int(visit.size()); head++) {
        int i = visit[head];
        assert(level[i] < 254);
        for (int p : s.prev[i])
          if (level[p] == 255) {
            level[p] = 1 + level[i];
            visit.push_back(p);
          }
      }
      peak = int(level.capacity() + 2 * visit.capacity());
    }
    start = int(*min_element(level.begin(), level.begin() + 8)) - 6;
    assert(start == 22 && peak <= caps[0]);
    fee = elapsed(t);
  }
  void show() {
    cout << " " << fee << " " << peak;
    for (int k = 0; k < 8; k++)
      cout << " " << int(level[k]);
  }
};

struct Activated {
  vector<int> order;
  vector<uint8_t> bits;
  Packed P[2];
  Arrival *H = nullptr;
  ns setup = 0;
  ns direct[27] = {}, skip[22] = {}, calendar[5] = {};
  int queries[5] = {}, reads[5] = {}, paths[5] = {}, wins[5] = {};
  void make(Arrival &A) { H = &A; }
  void run(int r, vector<int> &ref, const vector<Eight> &entries,
           const vector<int> &best, const vector<int> &before,
           const vector<int> &fees, const Map &D, const vector<Path> &pool,
           bool) {
    int n = int(order.size()), a = r - H->start;
    assert(0 <= r && r < 27);
    if (!a) {
      auto t = Clock::now();
      bits.assign(5 * n, 0);
      for (int j = 0; j < n; j++)
        for (int k = 0; k < 8; k++)
          for (int u =
                   max(0, int(H->level[entries[order[j]][k] % H->alphabet]) -
                              H->start);
               u < 5; u++)
            bits[n * u + j] |= uint8_t(1 << k);
      setup = elapsed(t);
      assert(H->level.capacity() + bits.capacity() <= caps[0]);
      for (int h = 0; h < 2; h++)
        P[h].make(n, caps[1], h == 1);
    }
    int check = -1, winning = -1;
    auto scan = [&](auto kind, int h, bool write) {
      constexpr int type = decltype(kind)::value;
      auto t = Clock::now();
      auto *index = type == 2 ? &P[h] : nullptr;
      if constexpr (type == 2)
        index->target =
            index->gradual ? min(index->limit, index->paid / 4) : index->limit;
      int count = 0, total = 0, Q = 0, W = 0;
      for (int j = 0; j < n; j++) {
        int p = order[j];
        int found = 0, fee = best[p];
        unsigned b = 255;
        if constexpr (type == 1) {
          b = bits[n * a + j];
          W += b != 0;
        }
        while (b) {
          int k = __builtin_ctz(b);
          b &= b - 1;
          Two options{};
          if constexpr (type == 2)
            options =
                index->ask(8 * j + k, entries[p][k], D, a, index->trial[a]);
          else {
            auto pos = D.find(entries[p][k]);
            if (pos != D.end())
              options = pos->second;
          }
          Q++;
          for (int q : options)
            if (q) {
              count++;
              if (pool[q].next != before[p] && fees[p] + pool[q].cost < fee) {
                found = q;
                fee = fees[p] + pool[q].cost;
              }
            }
        }
        total += found > 0;
        if (write)
          ref[p] = found;
        else
          assert(ref[p] == found);
      }
      if constexpr (type == 2)
        index->finish(n, a);
      ns dt = elapsed(t);
      if (check < 0)
        check = count, winning = total;
      assert(count == check && total == winning);
      if constexpr (type == 0) {
        direct[r] = dt;
        assert(Q == n * 8);
      }
      if constexpr (type == 1) {
        calendar[a] = dt;
        queries[a] = Q;
        paths[a] = W;
        reads[a] = count;
        wins[a] = total;
      }
      if constexpr (type == 2)
        index->trial[a].work = dt;
    };
    using Native = integral_constant<int, 0>;
    using Sparse = integral_constant<int, 1>;
    using Index = integral_constant<int, 2>;
    if (a < 0) {
      auto t = Clock::now();
      // The physical solver initializes all candidate slots to zero.
      // Under a certified empty return, no slot needs a map access.
      if (!knownAbsent(r, H->start))
        abort();
      skip[r] = elapsed(t);
      scan(Native{}, 0, true);
      assert(check == 0 && winning == 0);
      return;
    }
    for (int i = 0; i < 4; i++) {
      int j = (a + i) % 4;
      if (j == 0)
        scan(Native{}, 0, i == 0);
      if (j == 1)
        scan(Sparse{}, 0, i == 0);
      if (j >= 2)
        scan(Index{}, j - 2, i == 0);
    }
  }
  void audit(const vector<Eight> &entries) const {
    for (auto &c : P)
      for (int j = 0; j < int(c.ids.size()); j++) {
        auto id = c.ids[j];
        if (id != rejected)
          assert(c.slots[id].key == entries[order[j / 8]][j % 8]);
      }
  }
  void show() {
    cout << " " << order.size() << " " << bits.capacity() << " " << setup;
    for (auto x : direct)
      cout << " " << x;
    for (auto x : skip)
      cout << " " << x;
    for (int i = 0; i < 5; i++)
      cout << " " << calendar[i] << " " << queries[i] << " " << paths[i] << " "
           << reads[i] << " " << wins[i];
    for (auto &p : P) {
      cout << " " << p.peak << " " << p.setup;
      for (int i = 0; i < 5; i++) {
        auto r = p.trial[i];
        cout << " " << r.work << " " << r.bought << " " << r.failed << " "
             << r.claimed << " " << r.positive << " " << r.negative;
      }
    }
  }
};
} // namespace
