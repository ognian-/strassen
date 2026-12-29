// Count actual closed words and inspect the possible new origins.
// Shares the checked rational pivot arithmetic, not the search.
#define main UNUSED_closing_driver
#include "_closing.cpp"
#undef main
#include <array>
#include <map>
#include <set>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using U = unsigned long long;
using Count = unsigned __int128;
using State = array<unsigned char, 16>;
static int L;
static U before[46], block[46];
static string least_word(const string &w, int cut) {
  // For a fixed trace the order of dependent events survives a change of wall.
  int a[46];
  for (int i = 0; i < L; ++i)
    a[i] = (w[i] + n - 1 - cut) % n;
  U done = 0, options = 0;
  string result;
  result.reserve(L);
  for (int i = 0; i < L; ++i)
    if (!before[i])
      options |= U(1) << i;
  for (int k = 0; k < L; ++k) {
    int i = __builtin_ctzll(options);
    for (U r = options & (options - 1); r; r &= r - 1) {
      int j = __builtin_ctzll(r);
      if (a[j] < a[i])
        i = j;
    }
    result += char(a[i]);
    done |= U(1) << i;
    options ^= U(1) << i;
    for (U r = block[i]; r; r &= r - 1) {
      int j = __builtin_ctzll(r);
      if (!(before[j] & ~done))
        options |= U(1) << j;
    }
  }
  return result;
}
static W dependencies(const string &w) {
  W used = 0;
  for (int i = 0; i < L; ++i)
    before[i] = block[i] = 0;
  U last[16] = {};
  for (int i = 0; i < L; ++i) {
    int a = static_cast<unsigned char>(w[i]);
    used |= 1u << a;
    before[i] =
        last[a] | last[(a + 1) % n] | last[(a + n - 1) % n] | last[(a + m) % n];
    for (U r = before[i]; r; r &= r - 1)
      block[__builtin_ctzll(r)] |= U(1) << i;
    last[a] = U(1) << i;
  }
  return used;
}

static map<string, int> classes;
static void rotations(const string &w, set<string> &words) {
  W used = dependencies(w);
  for (int k = 0; k < n; ++k)
    if (!(used >> k & 1))
      words.insert(least_word(w, k));
}
static void add_trace(string w) {
  // Cheap screen for an order with the same class and wall.
  dependencies(w);
  string key = least_word(w, n - 1);
  if (classes.count(key))
    return;
  set<string> words;
  for (int flip = 0; flip < 2; ++flip) {
    rotations(w, words);
    reverse(w.begin(), w.end());
    rotations(w, words);
    for (char &x : w)
      x = n - 1 - x;
  }
  for (const string &u : words)
    classes.emplace(u, 0);
  classes[*words.begin()] = int(words.size());
}

static inline void increment(Count &x, Count y) {
  Count sum;
  bool bad = __builtin_add_overflow(x, y, &sum);
  assert(!bad);
  x = sum;
}
static string numerals(Count v) {
  if (v < 10)
    return string(1, char('0' + v));
  return numerals(v / 10) + char('0' + v % 10);
}

struct Node {
  State p;
  U mask;
  int level;
  int parent, last, price;
  Count ways[23];
};
static Count total[23][31];
static string winner[23][31];
static I examined, possible, near[32], raw;
static U answer_id[32];
static string shiftExample[32];
static int signed_id[65536], seen_id[65536];
static W masks[46];
static int bits;
static void shift(const Node &cur, const string &w) {
  ++examined;
  assert(examined < 2000000000LL);
  W inverse[16], move = 0, cover = 0;
  for (int j = 0; j < n; ++j) {
    inverse[cur.p[j]] = 1u << j;
    if (cur.p[j] != j)
      move |= 1u << j;
  }
  W terms[46];
  int distinct = 0;
  for (int j = 0; j < L; ++j) {
    W a = masks[j], b = a & ~move;
    for (W r = a & move; r; r &= r - 1)
      b |= inverse[__builtin_ctz(r)];
    int code = signed_id[b];
    if (code && seen_id[code] != examined) {
      seen_id[code] = int(examined);
      cover |= table[b].nz;
      terms[distinct++] = b;
    }
    if (distinct + L - j - 1 < d - 1)
      return;
  }
  if (distinct < d - 1 || __builtin_popcount(cover) < d - 1)
    return;
  ++possible;
  int rank = 0;
  for (int i = 0; i < distinct; ++i)
    rank += (add(terms[i]) >= 0);
  for (int i = 0; i < d; ++i)
    basis[i].nz = 0;
  if (rank < d - 1)
    return;
  ++near[rank];
  if (rank == d) {
    std::printf("option %llu", cur.mask);
    for (int a : w)
      std::printf(" %d", a);
    std::puts("");
  }
  if (shiftExample[rank].empty()) {
    shiftExample[rank] = w;
    answer_id[rank] = cur.mask;
  }
}
static void process(const string &w, int copies) {
  dependencies(w);
  Front x;
  x.start();
  bits = 0;
  int rat = 0;
  for (int i = 0; i < L; ++i) {
    int j = static_cast<unsigned char>(w[i]);
    assert(j >= 0 && j + 1 < n);
    x.swap(j, j + 1, j % m);
    masks[i] = x.slot[j % m];
    bits += add_binary(masks[i]) >= 0;
    rat += add(masks[i]) >= 0;
  }
  assert(rat == d);
  for (int i = 0; i < d; ++i)
    basis[i].nz = 0;
  for (int i = 0; i < n; ++i)
    assert(x.p[i] == i);
  for (int i = 0; i < d; ++i)
    binary[i] = 0;
  vector<Node> nodes;
  nodes.reserve(256);
  unordered_map<U, int> locate;
  nodes.emplace_back(Node{});
  nodes[0].ways[0] = 1;
  for (int i = 0; i < n; ++i)
    nodes[0].p[i] = i;
  U all = (U(1) << L) - 1;
  for (size_t v = 0; v < nodes.size(); ++v) {
    // A copy survives vector growth. Each ideal has exactly one permutation.
    const Node cur = nodes[v];
    if (cur.mask == all) {
      assert(!cur.level && v + 1 == nodes.size());
      for (int h = cur.price; h <= L / 2; ++h) {
        Count a;
        bool bad = __builtin_mul_overflow(cur.ways[h], Count(copies), &a);
        assert(!bad);
        increment(total[h][bits], a);
      }
      string &save = winner[cur.price][bits];
      if (save.empty()) {
        for (int k = int(v); k; k = nodes[k].parent)
          save += w[nodes[k].last];
        reverse(save.begin(), save.end());
      }
      break;
    }
    if (cur.mask)
      shift(cur, w);
    for (U r = all ^ cur.mask; r; r &= r - 1) {
      int k = __builtin_ctzll(r);
      if (before[k] & ~cur.mask)
        continue;
      int j = static_cast<unsigned char>(w[k]);
      U mask = cur.mask | (U(1) << k);
      auto it = locate.emplace(mask, int(nodes.size()));
      if (it.second) {
        nodes.emplace_back(Node{});
        Node &z = nodes.back();
        z.p = cur.p;
        z.mask = mask;
        z.level = cur.level + (cur.p[j] < cur.p[j + 1] ? 1 : -1);
        assert(z.level >= 0 && z.level <= L / 2);
        swap(z.p[j], z.p[j + 1]);
        z.price = 50;
      }
      Node &z = nodes[it.first->second];
      int fee = max(z.level, cur.price);
      if (fee < z.price) {
        z.price = fee;
        z.parent = int(v);
        z.last = k;
      }
      for (int a = cur.price; a <= L / 2; ++a)
        increment(z.ways[max(a, z.level)], cur.ways[a]);
    }
  }
}

static void show(const string &w) {
  for (int a : w)
    printf(" %d", a);
  puts("");
}
int main() {
  int N;
  assert(scanf("%d%d%d", &m, &d, &N) == 3);
  assert(m <= 8 && d >= 2 && d <= 30);
  n = 2 * m;
  int x;
  for (int i = 0; i < d; ++i)
    assert(scanf("%d", &x) == 1);
  map<vector<int>, int> names;
  for (int t = 0; t < N; ++t) {
    int a;
    assert(scanf("%d", &a) == 1);
    vector<int> v;
    int sign = 0;
    for (int i = 0; i < d; ++i) {
      assert(scanf("%d", &x) == 1);
      if (!sign && x)
        sign = x > 0 ? 1 : -1;
      v.push_back(sign * x);
      table[a].a[i] = x;
      if (x)
        table[a].nz |= 1u << i;
      if (x % 2)
        modrow[a] |= 1u << i;
    }
    if (sign)
      signed_id[a] = names.emplace(v, int(names.size()) + 1).first->second;
  }
  assert(scanf("%d", &L) == 1 && L <= 44);
  char head[64];
  while (scanf("%63s", head) == 1 && string(head) == "root") {
    string w;
    for (int i = 0; i < L; ++i) {
      assert(scanf("%d", &x) == 1 && x >= 0 && x + 1 < n);
      w += char(x);
    }
    ++raw;
    add_trace(w);
  }
  I groups = 0;
  for (const auto &[w, c] : classes)
    if (c) {
      process(w, c);
      ++groups;
    }
  printf("totals %lld %zu %lld %lld %lld\n", raw, classes.size(), groups,
         examined, possible);
  for (int j = 0; j <= L / 2; ++j)
    for (int b = 0; b <= d; ++b)
      if (total[j][b]) {
        printf("count %d %d %s", j, b, numerals(total[j][b]).c_str());
        show(winner[j][b]);
      }
  for (int b = d - 1; b <= d; ++b) {
    printf("shift %d %lld %llu", b, near[b], answer_id[b]);
    show(shiftExample[b]);
  }
}
