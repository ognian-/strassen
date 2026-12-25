// Same sorted caches and pilots as campaign LIII. Direct installation
// observes only the scanned keys, with no frequency table or future values.
#define Batch PriorSchedule
#include "../fiftythree/_bench.hpp"
#undef Batch

namespace {
using Map = unordered_map<int, Two>;
constexpr int rounds_billed = 40;
constexpr int caps[2] = {262144, 1048576};
constexpr uint16_t rejected = 65535;
struct Cell {
  // D only grows during an epoch. Its value addresses survive rehash.
  const Two *value = nullptr;
  int key = -1;
  int seen = -1;
};
static_assert(sizeof(Cell) == 16 && sizeof(uint16_t) == 2);
struct Receipt {
  ns work = 0;
  int bought = 0, failed = 0, claimed = 0, positive = 0, negative = 0;
};
struct Packed {
  int limit = 0, peak = 0;
  vector<uint16_t> ids;
  vector<Cell> slots;
  int paid = 0, target = 0;
  ns setup = 0;
  bool gradual;
  Receipt trial[rounds_billed];
  void make(int n, int cap, bool wait) {
    auto start = Clock::now();
    gradual = wait;
    limit = min(n * 8, cap / 4);
    ids.reserve(limit);
    slots.resize(min<size_t>(rejected, (cap - 2 * limit) / sizeof(Cell)));
    peak = int(ids.capacity() * 2 + slots.capacity() * sizeof(Cell));
    assert(!slots.empty() && peak <= cap);
    setup = elapsed(start);
  }
  inline Two ask(int j, int key, const Map &D, int r, Receipt &bill) {
    if (j < target) {
      if (j == int(ids.size())) {
        auto u = uint32_t(key) * 2654435761u;
        uint16_t p = uint16_t((uint64_t(u) * slots.size()) >> 32);
        auto &m = slots[p];
        bill.bought++;
        if (m.key == -1) {
          bill.claimed++;
          m.key = key;
        }
        if (m.key != key) {
          bill.failed++;
          p = rejected;
        }
        ids.push_back(p);
      }
      uint16_t id = ids[j];
      if (id != rejected) {
        auto &m = slots[id];
        // Never inspect the old pointer after a reset.
        if (m.seen >= 20 * (r / 20)) {
          if (m.value) {
            bill.positive++;
            return *m.value;
          }
          if (m.seen == r) {
            bill.negative++;
            return {};
          }
        }
        auto it = D.find(key);
        m.seen = r;
        m.value = it == D.end() ? nullptr : &it->second;
        return m.value ? *m.value : Two{};
      }
    }
    auto it = D.find(key);
    return it == D.end() ? Two{} : it->second;
  }
  void finish(int n, int r) {
    auto &b = trial[r];
    assert(int(ids.size()) == target);
    int reads = 8 * n - b.positive - b.negative;
    assert(reads >= 0);
    if (gradual)
      assert(4 * target <= paid);
    paid += reads;
  }
  void show() {
    cout << " " << limit << " " << peak << " " << slots.size() << " " << setup;
    for (auto c : trial)
      cout << " " << c.work << " " << c.bought << " " << c.failed << " "
           << c.claimed << " " << c.positive << " " << c.negative;
  }
};

struct Batch {
  vector<int> order;
  Cache cache[3];
  Packed packed[4];
  ns full[rounds_billed] = {}, checks[rounds_billed] = {}, shorter = 0;
  ns sorted[2][rounds_billed] = {};
  void make(const vector<Eight> &entries) {
    cache[0].make(entries, order, 32768);
    for (int i = 0; i < 2; i++) {
      cache[i + 1].make(entries, order, caps[i]);
      for (int w = 0; w < 2; w++)
        packed[2 * i + w].make(int(order.size()), caps[i], w);
    }
  }
  void run(int round, vector<int> &ref, const vector<Eight> &entries,
           const vector<int> &best, const vector<int> &before,
           const vector<int> &fees, const Map &D, const vector<Path> &pool,
           bool timed) {
    ns count = -1;
    auto scan = [&](auto kind, int which, int n, bool write) {
      constexpr int type = decltype(kind)::value;
      auto t = Clock::now();
      ns used = 0, hits = 0;
      Cache *c = type == 1 ? &cache[which] : nullptr;
      Packed *p = type == 2 ? &packed[which] : nullptr;
      if constexpr (type == 2)
        p->target = p->gradual ? min(p->limit, p->paid / 4) : p->limit;
      for (int j = 0; j < n; j++) {
        int a = order[j];
        int found = 0, fee = best[a];
        for (int k = 0; k < 8; k++) {
          Two options{};
          if constexpr (type == 2) {
            options =
                p->ask(j * 8 + k, entries[a][k], D, round, p->trial[round]);
          } else {
            int id = -1;
            if constexpr (type == 1)
              if (j < c->limit)
                id = c->ids[j][k];
            if (id >= 0 && c->stamp[id] == round) {
              options = c->keep[id];
              hits++;
            } else {
              auto it = D.find(entries[a][k]);
              if (it != D.end())
                options = it->second;
              if (id >= 0) {
                c->stamp[id] = round;
                c->keep[id] = options;
              }
            }
          }
          for (int q : options)
            if (q) {
              used++;
              if (pool[q].next != before[a] && fees[a] + pool[q].cost < fee) {
                found = q;
                fee = fees[a] + pool[q].cost;
              }
            }
        }
        if (write)
          ref[a] = found;
        else
          assert(ref[a] == found);
      }
      if constexpr (type == 2)
        p->finish(n, round);
      ns dt = elapsed(t);
      if constexpr (type == 1)
        assert(hits == c->duplicates);
      if (n == int(order.size())) {
        if (count < 0)
          count = used;
        assert(count == used);
        if (timed) {
          if constexpr (type == 0)
            full[round] = dt;
          if constexpr (type == 1)
            if (which > 0)
              sorted[which - 1][round] = dt;
          if constexpr (type == 2)
            p->trial[round].work = dt;
        }
      }
      return dt;
    };
    int n = int(order.size());
    using Native = integral_constant<int, 0>;
    using Tree = integral_constant<int, 1>;
    using Index = integral_constant<int, 2>;
    if (!timed) {
      scan(Native{}, 0, n, true);
      return;
    }
    for (int k = 0; k < 7; k++) {
      int j = (k + round) % 7;
      if (!j)
        scan(Native{}, 0, n, k == 0);
      else if (j < 3)
        scan(Tree{}, j, n, k == 0);
      else
        scan(Index{}, j - 3, n, k == 0);
    }
    checks[round] = count;
    if (round < 2) {
      auto &c = cache[0];
      if (!round)
        shorter += scan(Native{}, 0, c.limit, false);
      c.bill[0] += scan(Tree{}, 0, c.limit, false);
      if (round)
        shorter += scan(Native{}, 0, c.limit, false);
    }
  }
  void audit(const vector<Eight> &entries) const {
    // All accepted occurrence identifiers point to their own immutable key.
    for (const auto &P : packed) {
      for (int j = 0; j < int(P.ids.size()); j++) {
        auto id = P.ids[j];
        if (id != rejected)
          assert(P.slots[id].key == entries[order[j / 8]][j % 8]);
      }
    }
  }
  void show() {
    cout << " " << order.size() << " " << shorter;
    cache[0].show();
    for (ns x : full)
      cout << " " << x;
    for (ns x : checks)
      cout << " " << x;
    for (int i = 0; i < 2; i++) {
      cache[i + 1].show();
      for (ns x : sorted[i])
        cout << " " << x;
    }
    for (auto &P : packed)
      P.show();
  }
};
} // namespace
