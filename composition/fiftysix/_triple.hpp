// Sixth independent treatment added to the LV native timer.
#include "../fiftyfive/_paidjets.hpp"
#include "_packed.hpp"
namespace {
int triple(int k) {
  int slot = k / 8, shift = 7 * slot, i = shift >> 3;
  int bits = codes[i];
  if (i + 1 < int(sizeof(codes)))
    bits += int(codes[i + 1]) << 8;
  int id = (bits >> (shift & 7)) & 127;
  int a = k % 8 + 1, x = a / 3, y = a % 3;
  int type = (x != 2 && y != 2) ? 0 : ((x != 1 && y != 1) ? 2 : 1);
  return dict105[3 * id + type];
}
struct Compared {
  Arrival *gate;
  vector<int> order;
  vector<uint8_t> exact, count, packed;
  vector<const Two *> index[2];
  int first = 0, accept = 0;
  ns survey = 0, build[5] = {}, skip[22] = {};
  Results bill[6][5];
  void make(Arrival &g) {
    gate = &g;
    assert(sizeof(codes) == 1801 && sizeof(dict105) == 315);
    for (int i = 0; i < g.alphabet; ++i)
      assert(triple(i) == g.level[i]);
  }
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
    for (int j = 0; j < 3; j++) {
      auto a = Clock::now();
      auto &b = j == 0 ? exact : j == 1 ? count : packed;
      b.assign(5 * n, 0);
      for (int i = 0; i < n; i++) {
        for (int k = 0; k < 8; k++) {
          int key = entries[order[i]][k];
          int start = j == 2 ? triple(key % gate->alphabet) - 22
                      : j    ? eligible(key)
                             : int(gate->level[key % gate->alphabet]) - 22;
          assert(start >= 0);
          for (int r = start; r < 5; r++)
            b[r * n + i] |= uint8_t(1 << k);
        }
      }
      build[j == 2 ? 4 : j] = elapsed(a);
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
    assert(packed == exact && packed.capacity() + 2116 <= caps[0]);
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
        if constexpr (type >= 2 && type <= 4)
          b = count[n * a + i];
        if constexpr (type == 5)
          b = packed[n * a + i];
        while (b) {
          int k = __builtin_ctz(b);
          b &= b - 1;
          int key = entries[p][k];
          const Two *pos = nullptr;
          if constexpr (type == 3 || type == 4) {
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
            if constexpr (type == 3 || type == 4) {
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
    for (int k = 0; k < 6; k++) {
      bool save = k == 0;
      switch ((k + a + n / 3750) % 6) {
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
      case 5:
        scan(integral_constant<int, 5>{}, save);
        break;
      case 4:
        scan(integral_constant<int, 4>{}, save);
        break;
      }
    }
    for (int j = 1; j < 6; j++) {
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
