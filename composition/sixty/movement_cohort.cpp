// At most one positive per group. p is the number of untested locations in
// the distinguished group, h packs the ordinary groups in sorted nibbles.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <array>
#include <map>
#include <vector>
#include <unordered_set>
using namespace std;
using K = uint64_t;
int bits(int m) { return m <= 1 ? 0 : 32 - __builtin_clz(m - 1); }
int length(K h) { return h ? (67 - __builtin_clzll(h)) / 4 : 0; }
K drop(K h, int i) {
  return (h & ((1ULL << (4 * i)) - 1)) | ((h >> (4 * i + 4)) << (4 * i));
}
K insertv(K h, int a) {
  if (!a)
    return h;
  int j = 0;
  while (((h >> j) & 15) && int((h >> j) & 15) < a)
    j += 4;
  return (h & ((1ULL << j) - 1)) | (K(a) << j) | ((h >> j) << (j + 4));
}
int gap = 1;
bool stopAtFive = false;
K encode(K h, int p, int k, int b, int q, bool tight) {
  return h | (K(k) << 44) | (K(b) << 47) | (K(p) << 52) | (K(q) << 56) |
         (K(tight) << 59) |
         (tight ? 0 : ((K(gap) << 60) | (K(stopAtFive) << 63)));
}
constexpr int L = 1 << 23;
K keys[L];
unsigned char values[L];
int filled;
int slot(K n) {
  K m = n ^ (n >> 30);
  m *= 0xbf58476d1ce4e5b9ULL;
  m ^= m >> 27;
  m *= 0x94d049bb133111ebULL;
  int x = (m ^ (m >> 31)) & (L - 1);
  while (keys[x] && keys[x] != n)
    x = (x + 1) & (L - 1);
  return x;
}
bool remember(K id, int move = 0) {
  int i = slot(id);
  assert(!keys[i]);
  keys[i] = id;
  values[i] = move;
  ++filled;
  assert(4 * filled < 3 * L);
  return move != 0;
}
bool can(K h, int p, int k, int b, int q, bool tight);
bool plain(K h, int k, int b) { return can(h, 0, k, b, 0, true); }
bool can(K h, int p, int k, int b, int q, bool tight) {
  if (b < 0)
    return false;
  if (q < 0) {
    if (tight || (stopAtFive && q < -1))
      return false;
    return stopAtFive ? can(h, p, k, b - gap, 0, true)
                      : plain(insertv(h, p), k, b - gap);
  }
  if (!k)
    return true;
  int n = length(h), cnt = n + (p > 0);
  if (cnt < k)
    return false;
  if (cnt == k) {
    int d = bits(p);
    for (K y = h; y; y >>= 4)
      d += bits(y & 15);
    return d <= b && (q >= bits(p) || (!tight && d <= b - gap &&
                                       (!stopAtFive || q + 1 >= bits(p))));
  }
  if (!p) {
    q = 0;
    tight = true;
  }
  K id = encode(h, p, k, b, q, tight);
  int i = slot(id);
  if (keys[i])
    return values[i] != 0;
  if (p) {
    // Restrict to a positive in p. A known positive rank of width p
    // needs ceil(log2 p) inspections even if other groups interleave.
    if (tight && bits(p) > q)
      return false;
    if (!plain(h, k - 1, b - bits(p) - gap * (bits(p) > q)))
      return false;
    if (!plain(insertv(h, p), k, b))
      return false;
  } else {
    K a[7] = {1};
    for (K y = h; y; y >>= 4)
      for (int z = k; z; z--)
        a[z] += a[z - 1] * (y & 15);
    if (a[k] > (1ULL << b))
      return false;
  }
  // Resolve a known positive subset immediately. Among all acceptable
  // positive ranks use the largest, since the negative child only shrinks.
  if (p) {
    for (int d = bits(p); d >= 0; --d) {
      if (!can(h, 0, k - 1, b - 1 - d, q - 1 - d, tight))
        continue;
      int take = min(p, 1 << d);
      if (can(h, p - take, k, b - 1, q - 1, tight))
        return remember(id, 240 + take);
      break;
    }
  }
  int last = 0;
  for (int j = n - 1; j >= 0; j--) {
    int s = (h >> (4 * j)) & 15;
    if (s == last)
      continue;
    last = s;
    K r = drop(h, j);
    for (int d = bits(s); d >= 0; --d) {
      if (!can(r, p, k - 1, b - 1 - d, q, tight))
        continue;
      int take = min(s, 1 << d);
      if (can(insertv(r, s - take), p, k, b - 1, q, tight))
        return remember(id, 16 * j + take);
      break;
    }
  }
  return remember(id);
}

unordered_set<K> sent;
void emit(K h, int p, int k, int b, int q, bool tight = true) {
  if (q < 0) {
    assert(!tight && q == -1 && stopAtFive && gap == 1);
    return emit(h, p, k, b - 1, 0);
  }
  assert(b >= 0);
  if (!k || k == length(h) + (p > 0))
    return;
  if (!p) {
    q = 0;
    tight = true;
  }
  auto key = encode(h, p, k, b, q, tight);
  if (!sent.insert(key).second)
    return;
  int w = values[slot(key)], i = w >> 4, m = w & 15, d = bits(m);
  assert(m > 0);
  printf("%llu %d %d %d %d %d %d %d\n", (unsigned long long)h, p, k, b, q,
         int(tight), i, m);
  if (i == 15) {
    emit(h, 0, k - 1, b - 1 - d, q - 1 - d, tight);
    emit(h, p - m, k, b - 1, q - 1, tight);
  } else {
    K r = drop(h, i);
    int s = (h >> (4 * i)) & 15;
    emit(r, p, k - 1, b - 1 - d, q, tight);
    emit(insertv(r, s - m), p, k, b - 1, q, tight);
  }
}

K without(int p) {
  K h = 0;
  bool removed = false;
  for (int x : {4, 5, 7, 8, 9, 9, 9, 10, 10, 11, 15}) {
    if (x == p && !removed) {
      removed = true;
      continue;
    }
    h = insertv(h, x);
  }
  assert(removed);
  return h;
}
bool open(K h, int p, int q, int first, bool same, bool tight) {
  if (same) {
    assert(p == first);
    return can(h, 0, 5, 25, q - 4, tight) && can(h, p - 8, 6, 28, q - 1, tight);
  }
  int i = 0;
  while (i < length(h) && int((h >> (4 * i)) & 15) != first)
    i++;
  assert(i < length(h));
  K r = drop(h, i);
  return can(r, p, 5, 25, q, tight) &&
         can(insertv(r, first - 8), p, 6, 28, q, tight);
}
void emitOpen(K h, int p, int q, int first, bool same, bool tight) {
  if (same) {
    emit(h, 0, 5, 25, q - 4, tight);
    emit(h, p - 8, 6, 28, q - 1, tight);
    return;
  }
  int i = 0;
  while (int((h >> (4 * i)) & 15) != first) ++i;
  K r = drop(h, i);
  emit(r, p, 5, 25, q, tight);
  emit(insertv(r, first - 8), p, 6, 28, q, tight);
}
void initial() {
  K all = insertv(without(4), 4);
  assert(!plain(all, 6, 28) && plain(all, 6, 29));
  printf("total 29\n");
  for (int p : {4, 5, 7, 8, 9, 10, 11, 15}) {
    K h = without(p);
    int d = 20, a = 20;
    while (!plain(h, 5, d))
      d++;
    while (!plain(h, 6, a))
      a++;
    printf("remove %d %d %d\n", p, d, a);
    for (int m = 1; m <= p; m++) {
      bool ok = (1 + bits(m) + d <= 29 && plain(insertv(h, p - m), 6, 28));
      if (ok)
        printf("first %d %d\n", p, m);
      assert(ok == ((p == 9 || p == 10) && m == 8));
    }
  }
}
void price(int p) {
  K h = without(p);
  int low = 0;
  while (!can(h, p, 6, 29, low, false))
    ++low;
  int high = bits(p);
  while (!can(h, p, 6, 29, high, true))
    ++high;
  printf("price %d %d %d\n", p, low, high);
  for (int first : {9, 10})
    for (int same = 0; same <= int(first == p); same++) {
      int a = low, b = high;
      while (!open(h, p, a, first, same, false))
        a++;
      while (!open(h, p, b, first, same, true))
        b++;
      printf("open %d %d %d %d %d\n", p, first, same, a, b);
      emitOpen(h, p, b, first, same, true);
    }
  fflush(stdout);
  emit(h, p, 6, 29, high);
}
void kink() {
  K h = without(10);
  for (bool stop : {false, true}) {
    stopAtFive = stop;
    for (gap = 1; gap <= 7; gap++) {
      if (!open(h, 10, 4, 10, false, false))
        break;
    }
    printf("gap %d %d\n", int(stop), gap - 1);
    assert(gap <= 7);
  }
  gap = 1;
  emitOpen(h, 10, 4, 10, false, false);
  stopAtFive = false;
}
using Board = vector<int>;
map<Board, int> decisions;
bool idle;
bool blind(Board H, int k, int b, int lag) {
  if (b < 0)
    return false;
  if (!k)
    return true;
  int n = int(H.size());
  if (n < k)
    return false;
  K h = 0;
  for (int x : H) {
    if (bits(x >> 3) > (x & 7))
      return false;
    h = insertv(h, x >> 3);
  }
  if (!plain(h, k, b))
    return false;
  if (n == k)
    return true;
  Board id = H;
  id.push_back(1024 * k + 32 * b + max(0, lag));
  auto [it, ok] = decisions.try_emplace(id, -1);
  if (!ok)
    return it->second >= 0;
  for (int i = 0; i < n; i++) {
    if (i && H[i] == H[i - 1])
      continue;
    if (!can(drop(h, i), H[i] >> 3, k, b, H[i] & 7, true))
      return false;
  }
  if (lag <= 0) {
    it->second = 0;
    return true;
  }
  for (int i = n - 1; i >= 0; i--) {
    int p = H[i] >> 3, q = H[i] & 7;
    if (!q || (i + 1 < n && H[i] == H[i + 1]))
      continue;
    Board R = H;
    R.erase(R.begin() + i);
    for (int d = min(bits(p), q - 1); d >= 0; --d) {
      if (!blind(R, k - 1, b - 1 - d, lag - 1 - d))
        continue;
      int m = min(p, 1 << d);
      if (m < p) {
        R.push_back(8 * (p - m) + q - 1);
        sort(R.begin(), R.end());
      }
      if (blind(R, k, b - 1, lag - 1)) {
        it->second = 16 * i + m;
        return true;
      }
      break;
    }
  }
  if (idle && blind(H, k, b - 1, lag - 1)) {
    it->second = 999;
    return true;
  }
  if (idle && b == 5 && lag == 1) {
    printf("clash %d", k);
    for (int x : H) printf(" %d", x);
    puts("");
  }
  return false;
}
map<Board, bool> used;
void hidden(Board H, int k, int b, int lag) {
  if (!k || k == int(H.size())) return;
  lag = max(0, lag);
  Board id = H;
  id.push_back(1024 * k + 32 * b + lag);
  if (!used.emplace(id, true).second) return;
  if (!lag) {
    K h = 0;
    for (int x : H) h = insertv(h, x >> 3);
    for (int i = 0; i < int(H.size()); i++)
      emit(drop(h, i), H[i] >> 3, k, b, H[i] & 7);
    return;
  }
  int action = decisions.at(id), i = action >> 4, m = action & 15;
  assert(m > 0 && action < 200);
  printf("hidden %d %d %d %d %d", k, b, lag, i, m);
  for (int x : H) printf(" %d", x);
  puts("");
  int p = H[i] >> 3, q = H[i] & 7;
  H.erase(H.begin() + i);
  hidden(H, k - 1, b - 1 - bits(m), lag - 1 - bits(m));
  if (p > m) {
    H.push_back(8 * (p - m) + q - 1);
    sort(H.begin(), H.end());
  }
  hidden(H, k, b - 1, lag - 1);
}
void delay() {
  Board H;
  for (int x : {4, 5, 7, 8, 9, 9, 9, 10, 10, 11, 15}) {
    int q = x == 4 ? 3 : x <= 10 ? 4 : 5;
    H.push_back(8 * x + q);
  }
  for (int d = 1; d <= 29; d++) {
    decisions.clear();
    bool a = blind(H, 6, 29, d);
    printf("lag %d %d %zu\n", d, int(a), decisions.size());
    fflush(stdout);
    if (a && d == 24)
      hidden(H, 6, 29, d);
    if (!a)
      break;
  }
  decisions.clear();
  idle = true;
  bool a = blind(H, 6, 29, 25);
  printf("idle 25 %d %zu\n", int(a), decisions.size());
}
int main(int argc, char **argv) {
  for (int i = 1; i < argc; i++) {
    int p = atoi(argv[i]);
    if (p == -1)
      kink();
    else if (p == -2)
      delay();
    else if (p)
      price(p);
    else
      initial();
  }
  printf("states %d\n", filled);
}
