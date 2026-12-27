// Loaded in place of LIV's instrumentation in the same physical suffix solver.
#define Arrival OldArrival
#define Activated OldActivated
#include "../fiftyfour/_activated.hpp"
#undef Arrival
#undef Activated

namespace {
struct Arrival : OldArrival {
  vector<uint8_t> length;
  int workspace;
  ns make_time;
  void make(const Solver &s, const vector<array<int, 4>> &table) {
    auto t = Clock::now();
    // Recover the two counts from the quotient automaton itself. Follow
    // both one-letter actions and check every consistency edge.
    int n = int(table.size());
    assert(n == 2058);
    length.assign(n, 255);
    vector<uint16_t> q;
    q.reserve(n);
    length[0] = 0;
    q.push_back(0);
    for (int i = 0; i < int(q.size()); i++) {
      int a = q[i], x = length[a] / 7, y = length[a] % 7;
      assert(table[a][1] == a);
      for (int j = 0; j < 2; j++) {
        int b = table[a][j + 2], z = 7 * ((x + 1 - j) % 7) + (y + j) % 7;
        if (length[b] == 255) {
          length[b] = z;
          q.push_back(b);
        }
        assert(length[b] == z);
      }
    }
    assert(int(q.size()) == n);
    for (auto &v : length)
      v = v / 7 + v % 7;
    workspace = int(length.capacity() + 2 * q.capacity());
    make_time = elapsed(t);
    OldArrival::make(s);
  }
  void show() {
    cout << " " << fee << " " << peak << " " << make_time << " " << workspace;
  }
};
struct Results {
  ns time = 0;
  int calls = 0, failed = 0, outside = 0, retained = 0, reuse = 0, options = 0,
      wins = 0;
  void print() {
    cout << " " << time << " " << calls << " " << failed << " " << outside
         << " " << retained << " " << reuse << " " << options << " " << wins;
  }
};
struct Activated {
  Arrival *gate;
  vector<int> order;
  vector<uint8_t> exact, count;
  vector<const Two *> index[2];
  int first = 0, accept = 0;
  ns survey = 0, build[4] = {}, skip[22] = {};
  Results bill[5][5];
  void make(Arrival &g) { gate = &g; }
  void prepare(const vector<Eight> &entries) {
    int n = int(order.size());
    auto eligible = [&](int e) {
      return 6 - int(gate->length[e % gate->alphabet / 8]);
    };
    auto t = Clock::now();
    for (int i = 0; i < 64; i++)
      for (int key : entries[order[i]])
        first += eligible(key) == 0;
    accept = first <= 128;
    survey = elapsed(t);
    for (int j = 0; j < 2; j++) {
      auto a = Clock::now();
      auto &b = j ? count : exact;
      b.assign(5 * n, 0);
      for (int i = 0; i < n; i++) {
        for (int k = 0; k < 8; k++) {
          int key = entries[order[i]][k];
          int start =
              j ? eligible(key) : int(gate->level[key % gate->alphabet]) - 22;
          assert(start >= 0);
          for (int r = start; r < 5; r++)
            b[r * n + i] |= uint8_t(1 << k);
        }
      }
      build[j] = elapsed(a);
    }
    for (int j = 0; j < 2; j++) {
      auto a = Clock::now();
      auto &v = index[j];
      int left = caps[j] - int(count.capacity() + gate->length.capacity());
      assert(left > 0 && sizeof(const Two *) == 8);
      v.assign(min(8 * n, left / 8), nullptr);
      build[j + 2] = elapsed(a);
      assert(int(v.capacity()) == int(v.size()));
    }
    for (int i = 0; i < 5 * n; i++)
      assert((exact[i] & ~count[i]) == 0);
  }
  void run(int r, vector<int> &ref, const vector<Eight> &entries,
           const vector<int> &best, const vector<int> &before,
           const vector<int> &fees, const Map &D, const vector<Path> &pool,
           bool) {
    int a = r - 22, n = int(order.size());
    if (a < 0) {
      auto t = Clock::now();
      if (!knownAbsent(r, gate->start))
        abort();
      skip[r] = elapsed(t);
      // A direct audit is excluded from all five gated clocks.
      for (int p : order)
        for (int k : entries[p]) {
          auto i = D.find(k);
          assert(i == D.end() || i->second == Two{});
        }
      return;
    }
    if (a == 0)
      prepare(entries);
    assert(a < 5);
    auto scan = [&](auto kind, bool save) {
      constexpr int type = decltype(kind)::value;
      auto t = Clock::now();
      auto &out = bill[type][a];
      for (int i = 0; i < n; i++) {
        int p = order[i], found = 0, fee = best[p];
        unsigned b = 255;
        if constexpr (type == 1)
          b = exact[n * a + i];
        if constexpr (type >= 2)
          b = count[n * a + i];
        while (b) {
          int k = __builtin_ctz(b);
          b &= b - 1;
          int key = entries[p][k];
          const Two *pos = nullptr;
          if constexpr (type >= 3) {
            auto &v = index[type - 3];
            if (8 * i + k < int(v.size())) {
              pos = v[8 * i + k];
              out.reuse += pos != nullptr;
            } else
              out.outside++;
          }
          if (!pos) {
            auto z = D.find(key);
            out.calls++;
            if (z == D.end()) {
              out.failed++;
              continue;
            }
            pos = &z->second;
            if constexpr (type >= 3) {
              auto &v = index[type - 3];
              if (8 * i + k < int(v.size())) {
                v[8 * i + k] = pos;
                out.retained++;
              }
            }
          }
          for (int q : *pos)
            if (q) {
              out.options++;
              if (pool[q].next != before[p] && fees[p] + pool[q].cost < fee) {
                found = q;
                fee = fees[p] + pool[q].cost;
              }
            }
        }
        out.wins += found != 0;
        if (save)
          ref[p] = found;
        else
          assert(ref[p] == found);
      }
      out.time = elapsed(t);
    };
    for (int k = 0; k < 5; k++) {
      bool save = k == 0;
      switch ((k + a + n / 3750) % 5) {
      case 0:
        scan(integral_constant<int, 0>{}, save);
        break;
      case 1:
        scan(integral_constant<int, 1>{}, save);
        break;
      case 2:
        scan(integral_constant<int, 2>{}, save);
        break;
      case 3:
        scan(integral_constant<int, 3>{}, save);
        break;
      case 4:
        scan(integral_constant<int, 4>{}, save);
        break;
      }
    }
    for (int j = 1; j < 5; j++) {
      assert(bill[0][a].options == bill[j][a].options);
      assert(bill[0][a].wins == bill[j][a].wins);
    }
    // Previous layer addresses survive insertion and rehash. Verify
    // this for every live slot, including the last interrupted build.
    for (auto &v : index)
      for (int j = 0; j < int(v.size()); j++)
        if (v[j]) {
          auto q = D.find(entries[order[j / 8]][j % 8]);
          assert(q != D.end() && v[j] == &q->second);
        }
  }
  void audit(const vector<Eight> &) {}
  void show() {
    cout << " " << order.size() << " " << first << " " << accept << " "
         << survey << " " << index[0].size() << " " << index[1].size();
    for (ns t : build)
      cout << " " << t;
    for (ns t : skip)
      cout << " " << t;
    for (auto &row : bill)
      for (auto &i : row)
        i.print();
  }
};
} // namespace
