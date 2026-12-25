// Paid retrospective and single-cache admission. One working cache,
// never a second shadow cache. The source stream is indexable.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <cstring>
#include <iostream>
#include <vector>

using namespace std;
using Z = uint64_t;
using Cell = uint16_t;
using B = uint8_t;
using Input = array<Cell, 4>;
constexpr int F = 1344, N = 14 * 2 * F, L = 70 * 2 * F, BATCH = 4096;
constexpr int length[4] = {42336, L, L, N};

int pick(int d, int x, int y) {
  for (int i = 1; i < 15; i++) {
    if (x && (i == x || i == (15 ^ x)))
      continue;
    if (y && (i == y || i == (15 ^ y) || i == (x ^ y) || i == (15 ^ x ^ y)))
      continue;
    if (!d--)
      return i;
  }
  assert(false);
  return 0;
}
Input query(int lane, int i, bool &positive) {
  Z offset = 0, v = i;
  int size = lane == 0 || lane == 3 ? N : L;
  bool alternate = false;
  if (lane == 0 && i >= 192) {
    int q = i - 192;
    int a = q / 9, b = q % 9;
    if (q >= (N - 192) / 8 * 9) {
      alternate = true;
      v = N - 192 + 8 * (q - (N - 192) / 8 * 9);
    } else if (b == 1) {
      alternate = true;
      v = 8 * a;
    } else
      v = 192 + 8 * a + b - (b > 0);
  }
  if (lane == 1 || lane == 2)
    offset = N;
  if (lane == 2) {
    size = 42 * F;
    if (i >= size) {
      v -= size;
      offset += size;
      size = 84 * F;
      if (v >= Z(size)) {
        v -= size;
        offset += size;
        size = 14 * F;
      }
    }
  }
  Z code = offset + (104729 * v + 53) % size;
  int f = code % F, t = code / F / 2;
  positive = (code / F) % 2 == 0;
  int a = pick(f / 96, 0, 0), b = pick(f / 8 % 12, a, 0), c = pick(f % 8, a, b);
  int x = 0, y = 0, z = 0;
  if (t < 35) {
    for (x = 0; x < 5; x++) {
      for (y = x + 1; y < 6; y++) {
        if (t < 6 - y) {
          z = y + 1 + t;
          break;
        }
        t -= 6 - y;
      }
      if (y < 6)
        break;
    }
    assert(x < y && y < z && z <= 6);
  } else if (t < 77) {
    x = y = (t - 35) / 6;
    z = (t - 35) % 6;
    if (z >= x)
      ++z;
  } else
    x = y = z = t - 77;
  auto row = [](unsigned u, int r) {
    return u * ((1u + 16 * (r & 1) + 128 * (r & 2) + 1024 * (r & 4)));
  };
  return {65535, Cell(row(a, x)),
          Cell(row(b, y) ^ (positive ? 0 : (row(a, 7 ^ x) ^ a))),
          Cell(row(c, z) ^ (alternate ? 65535 : 0))};
}

bool rank1(Cell u) {
  if (!u)
    return false;
  int p = 0;
  for (; u; u >>= 4)
    if (u & 15) {
      if (!p)
        p = u & 15;
      else if (p != (u & 15))
        return false;
    }
  return true;
}
bool direct(Input a) {
  int piv[4]{};
  Cell words[16]{};
  int rank = 0;
  for (int m = 1; m < 16; m++) {
    auto u = words[m] = words[m & (m - 1)] ^ a[countr_zero(unsigned(m))];
    if (rank1(u))
      for (unsigned t = m; t;) {
        int b = countr_zero(t);
        if (piv[b])
          t ^= piv[b];
        else {
          piv[b] = t;
          rank++;
          break;
        }
      }
  }
  return rank == 4;
}
bool hot(Input a) {
  // The identity and at most one other matrix among the four rows.
  unsigned u = 0;
  for (int j = 1; j <= 3; j++) {
    unsigned x = 0;
    for (int k = 0; k < 4; k++)
      x |= unsigned(((a[k] >> (4 * j)) ^ a[k]) & 15) << (4 * k);
    if (x && u && u != x)
      return false;
    if (x)
      u = x;
  }
  return true;
}
template <int K> using Key = array<B, K>;
template <int K> Key<K> encode(Input a) {
  Key<K> k{};
  if constexpr (K == 32) {
    array<Cell, 16> U{};
    for (int i = 1; i < 16; i++)
      U[i] = U[i & (i - 1)] ^ a[countr_zero(unsigned(i))];
    sort(U.begin(), U.end());
    assert(U[0] == 0);
    memcpy(k.data(), U.data(), 32);
  } else {
    static_assert(K == 5);
    // Normalize the projection to the first nibble. Column 15 is known.
    assert(a[0] == 65535);
    for (int j = 1; j < 4; j++)
      if (a[j] & 8)
        a[j] ^= a[0];
    Z q = 0;
    for (int j = 1; j < 4; j++) {
      int b = 1 << (j - 1), h = j;
      while (h < 4 && !(a[h] & b))
        h++;
      assert(h < 4);
      swap(a[h], a[j]);
      for (int i = 1; i < 4; i++)
        if (i != j && (a[i] & b))
          a[i] ^= a[j];
    }
    for (int i = 1; i < 4; i++)
      q |= Z(a[i] >> 4) << (12 * (i - 1));
    for (int j = 0; j < K; j++)
      k[j] = q >> (8 * j);
  }
  return k;
}
struct Bill {
  Z queries = 0, hits = 0, hotHits = 0, misses = 0, evicted = 0, tree = 0,
    changed = 0;
  Z keys = 0, flags = 0, trainKeys = 0, fit = 0, probe = 0, decrements = 0;
  Z shadow = 0, changes = 0, arms = 0, credit = 0, fee = 0, entries = 0;
  Z capacity = 0, quota = 0, live = 0, approvals = 0;
  void report() {
    for (auto u : {queries,    hits,     hotHits, misses,    evicted,  tree,
                   changed,    keys,     flags,   trainKeys, fit,      probe,
                   decrements, shadow,   changes, arms,      credit,   fee,
                   entries,    capacity, quota,   live,      approvals})
      cout << ' ' << u;
  }
};

template <int K> struct Bank {
  B *store;
  int cap;
  int root = 0, first = 0, last = 0, used = 0;
  static constexpr int stride = K + 9;
  B *start(int v) {
    assert(v && v <= used);
    return store + (v - 1) * stride;
  }
  // Left, right, older and newer as four two-byte indices (zero is null).
  int get(int v, int d) {
    if (!v) {
      assert(d == 0);
      return root;
    }
    Cell x;
    memcpy(&x, start(v) + K + 1 + 2 * d, 2);
    return x;
  }
  void set(int v, int d, Cell x) {
    if (!v) {
      assert(d == 0);
      root = x;
      return;
    }
    memcpy(start(v) + K + 1 + 2 * d, &x, 2);
  }
  int find(const B *k, int &p, int &d, Bill &bill) {
    p = 0;
    d = 0;
    int t = root;
    while (t) {
      int c = memcmp(k, start(t), K);
      bill.tree++;
      if (!c)
        break;
      p = t;
      d = c > 0;
      t = get(t, d);
    }
    return t;
  }
  void detach(int v) {
    int a = get(v, 2), b = get(v, 3);
    if (a)
      set(a, 3, b);
    else
      first = b;
    if (b)
      set(b, 2, a);
    else
      last = a;
  }
  void append(int v) {
    set(v, 2, last);
    set(v, 3, 0);
    if (last)
      set(last, 3, v);
    else
      first = v;
    last = v;
  }
  void erase(int t, Bill &bill) {
    int p, d;
    int f = find(start(t), p, d, bill);
    assert(f == t);
    int l = get(t, 0), r = get(t, 1);
    if (!l || !r)
      set(p, d, l ? l : r);
    else {
      int parent = t, c = r;
      while (get(c, 0)) {
        parent = c;
        c = get(c, 0);
        bill.changed++;
      }
      if (parent != t) {
        set(parent, 0, get(c, 1));
        set(c, 1, r);
      }
      set(c, 0, l);
      set(p, d, c);
    }
    detach(t);
  }
  bool ask(const Key<K> &k, Input a, bool feature, bool replay, Bill &bill) {
    int p, d;
    auto v = find(k.data(), p, d, bill);
    if (v) {
      detach(v);
      append(v);
      bill.hits++;
      bill.hotHits += feature;
      return start(v)[K] != 0;
    }
    if (used == cap) {
      v = first;
      erase(v, bill);
      bill.evicted++;
      int f = find(k.data(), p, d, bill);
      assert(!f);
    } else
      v = ++used;
    bool result = !replay && direct(a);
    bill.misses++;
    memcpy(start(v), k.data(), K);
    start(v)[K] = result;
    set(v, 0, 0);
    set(v, 1, 0);
    set(p, d, v);
    append(v);
    return result;
  }
};

struct Dictionary {
  B *p;
  int cap, used = 0;
  uint32_t count(int i) {
    uint32_t t;
    memcpy(&t, p + i * 36 + 32, 4);
    return t;
  }
  void write(int i, uint32_t x) { memcpy(p + i * 36 + 32, &x, 4); }
  int find(const Key<32> &k, Z &probes) {
    int l = 0, h = used;
    while (l < h) {
      int t = (l + h) / 2;
      probes++;
      int cmp = memcmp(k.data(), p + 36 * t, 32);
      if (!cmp)
        return t;
      if (cmp < 0)
        h = t;
      else
        l = t + 1;
    }
    return ~l;
  }
  void add(const Key<32> &k, Bill &bill) {
    int t = find(k, bill.fit);
    bill.trainKeys++;
    if (t >= 0) {
      write(t, count(t) + 1);
      return;
    }
    if (used < cap) {
      int j = ~t;
      memmove(p + (j + 1) * 36, p + j * 36, (used - j) * 36);
      memcpy(p + j * 36, k.data(), 32);
      write(j, 1);
      ++used;
      return;
    }
    int n = 0;
    for (int i = 0; i < used; i++) {
      uint32_t u = count(i);
      if (u > 1) {
        if (i != n)
          memcpy(p + 36 * n, p + 36 * i, 32);
        write(n++, u - 1);
      }
    }
    bill.decrements += used;
    used = n;
  }
  void train(Bill &bill) {
    Z base = 0;
    for (int u : {0, 5, 24, 29, 34, 39, 58, 63})
      base |= Z(1) << u;
    auto admit = [&](Z bits) {
      for (int k = 0; k < 3; k++) {
        Input r{};
        for (Z a = bits; a; a &= a - 1) {
          int i = countr_zero(a);
          int t = ((i >> (2 * k)) | (i << (6 - 2 * k))) & 63;
          r[t & 3] ^= Cell(1 << (t >> 2));
        }
        Key<32> v = encode<32>(r);
        if (!v[2] && !v[3])
          continue;
        add(v, bill);
        if (!direct(r))
          break;
      }
    };
    admit(base);
    for (int i = 0; i < 64; i++)
      admit(base ^ (Z(1) << i));
    for (int i = 0; i < 64; i++)
      for (int j = i + 1; j < 64; j++)
        admit(base ^ (Z(1) << i) ^ (Z(1) << j));
    assert(bill.trainKeys == 2081);
    bill.entries = used;
    bill.fee = 36 * cap;
  }
};

template <int K>
void batch(int lane, int mode, int begin, int end, int cap, int reserve,
           B *store, Dictionary &d, bool replay, Bill &bill) {
  Bank<K> ordinary{store, cap - reserve};
  Bank<K> protectedPart{store + (cap - reserve) * (K + 9), reserve};
  for (int i = begin; i < end; i++) {
    bool truth;
    Input r = query(lane, i, truth);
    bool answer = false;
    ++bill.queries;
    if (mode == 0)
      answer = direct(r);
    else if (mode == 1)
      answer = rank1(r[2]);
    else {
      auto k = encode<K>(r);
      ++bill.keys;
      if constexpr (K == 32)
        assert(k[2] || k[3]);
      bool feature = false;
      if (mode == 4) {
        if constexpr (K == 32)
          feature = d.find(k, bill.probe) >= 0;
        else {
          auto original = encode<32>(r);
          bill.keys++;
          feature = d.find(original, bill.probe) >= 0;
        }
      } else if (mode == 3 || mode == 6 || mode == 9) {
        feature = hot(r);
        ++bill.flags;
      }
      if (mode == 4)
        assert(!feature);
      bool use = reserve && feature;
      answer =
          (use ? protectedPart : ordinary).ask(k, r, feature, replay, bill);
    }
    if (!replay)
      assert(answer == truth);
    bill.approvals += answer;
  }
  bill.live = max(bill.live, Z(ordinary.used + protectedPart.used));
}

template <int K> Bill run(int lane, int mode, int bytes) {
  // Counters for reporting live outside decision state. 128 bytes are
  // charged for persistent bank heads, address, credit and control words.
  Bill bill;
  int extra = mode == 4 ? bytes / 144 : 0;
  int cap = (bytes - 128 - 36 * extra) / (K + 9);
  if (mode < 2)
    cap = 0;
  assert(cap >= 0 && cap <= 65535);
  vector<B> arena(36 * extra + cap * (K + 9));
  B empty = 0;
  B *store = cap ? arena.data() : &empty;
  Dictionary d{store, extra};
  if (extra) {
    d.train(bill);
    store += 36 * extra;
  }
  int q = cap - (3 * cap) / 4;
  bill.capacity = cap;
  bill.quota = (mode == 3 || mode == 4 || mode >= 6) ? q : 0;
  if (mode < 5) {
    batch<K>(lane, mode, 0, length[lane], cap, int(bill.quota), store, d, false,
             bill);
  } else {
    bool armed = mode == 6;
    int balance = 0;
    for (int i = 0; i < length[lane]; i += BATCH) {
      int j = min(i + BATCH, length[lane]);
      bool funded = mode == 9 && balance >= q;
      if (funded) {
        balance -= q;
      }
      if (mode == 9) {
        bill.changes += funded != armed;
        armed = funded;
      }
      Z before = bill.hits, recent = bill.hotHits;
      bill.arms += armed;
      batch<K>(lane,
               armed       ? 6
               : mode == 9 ? 9
                           : 5,
               i, j, cap, armed ? q : 0, store, d, false, bill);
      if (mode == 9)
        balance += int(bill.hotHits - recent);
      if (mode == 7 || mode == 8) {
        // Revisit only past addresses after clearing all resident entries.
        Bill alt;
        batch<K>(lane, armed ? 5 : 6, i, j, cap, armed ? 0 : q, store, d, true,
                 alt);
        bill.shadow += alt.queries;
        bill.tree += alt.tree;
        bill.changed += alt.changed;
        bill.flags += alt.flags;
        bill.keys += alt.keys;
        bill.evicted += alt.evicted;
        int net = int(alt.hits) - int(bill.hits - before);
        if (j < length[lane] && 15 * (net - q) >= (mode == 8 ? j - i : 0)) {
          bill.changes++;
          armed = !armed;
        }
      }
    }
    bill.credit = balance;
  }
  assert(bill.live <= Z(cap) && bill.queries == Z(length[lane]));
  assert(mode < 2 || bill.queries == bill.hits + bill.misses);
  return bill;
}
struct Job {
  int lane, mode, bytes, k;
};
int main(int argc, char **argv) {
  vector<Job> jobs;
  for (int lane = 0; lane < 4; lane++) {
    for (int mode = 0; mode < 2; mode++)
      jobs.push_back({lane, mode, 0, 32});
    for (int c : {4096, 16384, 32768})
      for (int k : {32, 5})
        for (int m = 2; m < 10; m++)
          jobs.push_back({lane, m, c, k});
  }
  using Clock = chrono::steady_clock;
  int rounds = argc == 1 ? 3 : atoi(argv[1]);
  for (int z = 0; z < rounds; z++) {
    if (z == 1)
      reverse(jobs.begin(), jobs.end());
    if (z == 2)
      rotate(jobs.begin(), jobs.begin() + 73, jobs.end());
    for (auto [l, m, b, k] : jobs) {
      auto start = Clock::now();
      auto bill = k == 5 ? run<5>(l, m, b) : run<32>(l, m, b);
      auto duration =
          chrono::duration_cast<chrono::nanoseconds>(Clock::now() - start)
              .count();
      cout << z << ' ' << l << ' ' << m << ' ' << b << ' ' << k;
      bill.report();
      cout << ' ' << duration << '\n';
    }
  }
}
