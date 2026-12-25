// Forward reachability for every simultaneous choice of five addition trees.
// Codes retain all labelled leaves and the entire forest of completed sums.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <vector>
using namespace std;
using K = uint64_t;
using V = uint32_t;
constexpr K B(int j) { return K{1} << j; }
constexpr K fixed_all = B(33) - 1;
constexpr V openings = (1u << 19) - 1;
constexpr V load_mask = 31u << 19;
// Slots 0..18 condition on the first move. 19,20 use single capacities.
// Slot 21 is the minimum peak. Slots 22..41 condition on at most
// 1..20 starts as lower-bounded by the positive rises in the total demand.
// 42 and 43 minimize starts separately. Each subsequent pair does
// so conditional on attaining the cut minimum at 14 and 15 respectively.
// The last two columns break the single-start-objective ties by single cut
// bill.
using Data = array<uint8_t, 50>;
struct Entry {
  K key;
  V value;
  Data distance;
};
int charge(int h) { return max(0, h - 14) + max(0, h - 15); }
Data advance(const Data &d, int h, int next, int which) {
  Data z;
  int q = charge(h), rise = max(0, charge(next) - q);
  for (int j = 0; j < 2; j++) {
    int step = next > h && h >= 14 + j;
    for (int k : {42, 44, 46})
      z[k + j] = d[k + j] + step;
    z[48 + j] = d[48 + j] + max(0, h - 14 - j);
  }
  for (int j = 0; j < 19; j++)
    z[j] = min(255, d[j] + q);
  if (which >= 0)
    z[which] = q;
  z[19] = d[19] + max(0, h - 14);
  z[20] = d[20] + max(0, h - 15);
  z[21] = max(h, int(d[21]));
  assert(0 <= rise && rise <= 2);
  for (int j = 22; j < 22 + rise; j++)
    z[j] = 255;
  for (int j = 22 + rise; j < 42; j++)
    z[j] = min(255, d[j - rise] + q);
  return z;
}

struct Layer {
  unique_ptr<Entry[]> data;
  size_t capacity = 0, n = 0;
  void init(size_t size) {
    capacity = bit_ceil(size_t(max(size, size_t(512))));
    if (capacity > B(29))
      throw length_error("frontier");
    data = make_unique<Entry[]>(capacity);
    n = 0;
  }
  void add(K key, V v, const Data &d) {
    K x = (key ^ (key >> 31)) * 0xff51afd7ed558ccdULL;
    x = (x ^ (x >> 33)) * 0xc4ceb9fe1a85ec53ULL;
    K j = (x ^ (x >> 33)) & (capacity - 1);
    for (;; j = (j + 1) & (capacity - 1)) {
      Entry &a = data[j];
      if (!a.value) {
        a = {key, v, d};
        ++n;
        if (n > capacity * 13 / 16)
          grow();
        return;
      }
      if (a.key == key) {
        assert(!((v ^ a.value) & load_mask));
        auto &u = a.distance;
        for (int j = 0; j < 2; j++) {
          if (d[42 + j] <= u[42 + j]) {
            u[48 + j] =
                d[42 + j] < u[42 + j] ? d[48 + j] : min(u[48 + j], d[48 + j]);
            u[42 + j] = d[42 + j];
          }
          if (d[19 + j] <= u[19 + j]) {
            for (int r : {44 + 2 * j, 45 + 2 * j})
              u[r] = d[19 + j] < u[19 + j] ? d[r] : min(u[r], d[r]);
          }
        }
        for (int i = 0; i < 42; i++)
          a.distance[i] = min(a.distance[i], d[i]);
        a.value = min(a.value, v) | ((a.value | v) & openings);
        return;
      }
    }
  }
  void grow() {
    auto old = move(data);
    auto m = capacity;
    init(2 * m);
    for (size_t j = 0; j < m; j++)
      if (old[j].value)
        add(old[j].key, old[j].value, old[j].distance);
  }
};
struct Join {
  K step, need;
  int a, b;
};
struct Forest {
  K single;
  int size;
  Join next[10];
};
struct Axis {
  Forest code[266]{};
  int N, T, k;
  K mask;
  int get(K key) const { return int((key >> k) & mask); }
  int read(int shift) {
    cin >> N >> T;
    k = shift;
    int width = int(bit_width(unsigned(N - 1)));
    mask = B(width) - 1;
    return k + width;
  }
};
Axis axes[5];
K bit[67]{}, uses[67]{}, need[33]{};
V open_gate[33]{};
int a[33]{}, b[33]{};
int total;
void setup() {
  int gate[33];
  for (int j = 0; j < 33; j++) {
    int i;
    cin >> i >> a[j] >> b[j];
    gate[j] = i;
    uses[a[j]] |= B(j);
    uses[b[j]] |= B(j);
    bit[i] = B(j);
  }
  int k = 0;
  for (int j = 0; j < 33; j++) {
    need[j] = bit[a[j]] | bit[b[j]];
    if (!need[j]) {
      int i = gate[j];
      assert((i >= 19 && i <= 31) || (39 <= i && i <= 41) ||
             (46 <= i && i <= 48));
      open_gate[j] = 1u << k++;
    }
  }
  assert(k == 19);
  int shift = 33;
  for (auto &L : axes) {
    shift = L.read(shift);
    assert(L.N <= 266 && shift <= 63);
    for (int i = 0; i < L.N; i++) {
      auto &f = L.code[i];
      int n;
      cin >> n;
      while (n--) {
        int j;
        cin >> j;
        assert(bit[j]);
        f.single |= bit[j];
      }
      cin >> f.size;
      assert(0 <= f.size && f.size <= 10);
      for (int j = 0; j < f.size; j++) {
        int u, v, p;
        cin >> u >> v >> p;
        assert(i < p && p < L.N);
        f.next[j] = {K(i ^ p) << L.k, bit[u] | bit[v], u, v};
      }
    }
  }
  cin >> total;
  assert(total == 1488375 && cin);
}
int main() {
  ios::sync_with_stdio(false);
  cin.tie(nullptr);
  setup();
  Layer cur;
  cur.init(1);
  Data init{};
  fill_n(init.begin(), 19, 255);
  init[42] = init[44] = init[46] = 1;
  cur.add(0, 15u << 19, init);
  for (int depth = 0; depth < 48; depth++) {
    Layer next;
    next.init(cur.n * (depth < 34 ? 24 : 19) / 10);
    K edges = 0;
    for (size_t j = 0; j < cur.capacity; j++) {
      const auto &[key, value, d] = cur.data[j];
      if (!value)
        continue;
      int load = (value >> 19) & 31;
      int cost = int(value >> 24) + max(0, load - 14) + max(0, load - 15);
      V first = value & openings;
      if (!depth)
        assert(load == 15 && cost == 1 && !first);
      assert(load <= 17 && load >= 1 && cost < 256);
      const Forest *F[5];
      K pending = 0, multiple = 0;
      for (int x = 0; x < 5; x++) {
        auto &L = axes[x];
        const Forest &f = L.code[L.get(key)];
        F[x] = &f;
        multiple |= pending & f.single;
        pending |= f.single;
      }
      K todo = (~key) & fixed_all;
      auto push = [&](K step, int drop, V origins) {
        int h = load + 1 - drop;
        if (h <= 17) {
          assert(origins);

          next.add(key ^ step, (V(cost) << 24) | (V(h) << 19) | origins,
                   advance(d, load, h, depth ? -1 : countr_zero(origins)));
          ++edges;
        }
      };
      for (K m = todo; m; m &= m - 1) {
        int i = countr_zero(m);
        if (need[i] & todo)
          continue;
        auto release = [&](int arg) {
          return !(pending & bit[arg]) && !(uses[arg] & (todo ^ B(i)));
        };
        push(B(i), release(a[i]) + release(b[i]), depth ? first : open_gate[i]);
      }
      auto release = [&](int arg) {
        return !(multiple & bit[arg]) && !(uses[arg] & todo);
      };
      for (const Forest *f : F)
        for (int j = 0; j < f->size; j++) {
          const auto &e = f->next[j];
          if (!(e.need & todo))
            push(e.step, release(e.a) + release(e.b), first);
        }
    }
    cout << depth + 1 << ' ' << next.n << ' ' << edges << '\n' << flush;
    cur = move(next);
  }
  vector<V> ans(total);
  vector<Data> dist(total);
  for (size_t j = 0; j < cur.capacity; j++) {
    const auto &[key, v, D] = cur.data[j];
    if (!v)
      continue;
    assert((key & fixed_all) == fixed_all && ((v >> 19) & 31) == 6);
    int pos = 0;
    for (auto &A : axes) {
      int r = A.get(key) - A.N + A.T;
      assert(r >= 0 && r < A.T);
      pos = pos * A.T + r;
    }
    assert(!ans[pos]);
    ans[pos] = v;
    dist[pos] = D;
    assert(*min_element(D.begin(), D.begin() + 19) == (v >> 24));
    for (int a = 0; a < 19; a++)
      assert(bool((v >> a) & 1) == (D[a] < 255));
  }
  cout.write(reinterpret_cast<const char *>(ans.data()), streamsize(total) * 4);
  cout.write(reinterpret_cast<const char *>(dist.data()),
             streamsize(total) * 50);
}
