// An open schedule with one loss. Explore all optimal binary completions.
// Input is the LVI signed table followed by _highroute.cpp's mode 14 output.
#define main UNUSED_closing_driver
#include "_closing.cpp"
#undef main
#include <array>
#include <map>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
using U = unsigned long long;
const int L = 33;
const U ALL = (U(1) << L) - 1;
const W RING = 65535;
struct Word {
  array<unsigned char, L> a;
  U before[L], rise, safe;
  W seam;
  int peakAt(U done) const {
    return 2 * __builtin_popcountll(done & rise) - __builtin_popcountll(done);
  }
  // First try the stored ordering, then all eligible next occurrences.
  // Once a path succeeds there is no need to count the other extensions.
  bool finish(U done, string *out = nullptr) const {
    if (done == ALL)
      return true;
    int height = peakAt(done);
    for (U r = ALL ^ done; r; r &= r - 1) {
      int i = __builtin_ctzll(r);
      U z = U(1) << i;
      if ((before[i] & ~done) || (height == 13 && (rise & z)))
        continue;
      if (out)
        *out += char(a[i]);
      if (finish(done | z, out))
        return true;
      if (out)
        out->pop_back();
    }
    return false;
  }
};
static vector<Word> words;
static long long singles[L + 1], bestcount, feasible;
static int bestcost = 100;
static int minMandatory = 100;
static int more = 0;
static int delayed = 0;
static I pairsTested = 0, pairsHit = 0;
static vector<pair<W, string>> savedPairs;
static string sample34;
static W sampleSeam;
static string purchase;
static U purchaseKeep;
static vector<int> first[L];
static void show(const string &x) {
  for (int a : x)
    printf(" %d", a);
  puts("");
}
static string full(const Word &r) { return string(r.a.begin(), r.a.end()); }

struct Three {
  U positive, negative;
  U nonzero() const { return positive | negative; }
  Three opposite() const { return {negative, positive}; }
  Three plus(Three other) const {
    U a = ~nonzero(), b = ~other.nonzero();
    return {(a & other.positive) | (b & positive) | (negative & other.negative),
            (a & other.negative) | (b & negative) |
                (positive & other.positive)};
  }
};
static Three ternary[65536];
static bool nonempty[65536], third;
static bool relations(const W *labels, U *out, U &safe) {
  Three basis3[30] = {}, group[27] = {};
  int size = 1;
  U values = (U(1) << 30) - 1;
  for (int i = 0; i < L; ++i) {
    Three v = ternary[labels[i]];
    v.positive |= U(1) << (30 + i);
    bool dependent = true;
    while (v.nonzero() & values) {
      int k = __builtin_ctzll(v.nonzero());
      if (v.negative >> k & 1)
        v = v.opposite();
      if (!basis3[k].nonzero()) {
        basis3[k] = v;
        dependent = false;
        break;
      }
      v = v.plus(basis3[k].opposite());
    }
    if (dependent) {
      if (size == 27)
        return false;
      for (int j = 0; j < size; ++j) {
        group[size + j] = group[j].plus(v);
        group[2 * size + j] = group[j].plus(v.opposite());
      }
      size *= 3;
    }
  }
  assert(size == 27);
  U present = 0;
  for (int i = 0; i < 27; ++i)
    present |= out[i] = group[i].nonzero() >> 30;
  safe &= present;
  return true;
}
static void addWord(Word r, int level) {
  W labels[L];
  Front x;
  x.start();
  W b[32] = {};
  U coefficients[32] = {};
  U safely = 0, live = 0, Y[3] = {};
  int total = 0;
  U last[16] = {};
  auto reduce = [&](W v, U u, bool grow) {
    while (v) {
      int j = __builtin_ctz(v);
      if (!b[j]) {
        assert(grow);
        b[j] = v;
        coefficients[j] = u;
        return U(0);
      }
      v ^= b[j];
      u ^= coefficients[j];
    }
    return u;
  };
  r.rise = 0;
  r.seam = RING;
  int h = 0;
  for (int i = 0; i < L; ++i) {
    int j = r.a[i];
    U z = U(1) << i;
    r.seam &= ~(1u << j);
    r.before[i] =
        last[j] | last[(j + 1) % 16] | last[(j + 15) % 16] | last[(j + 8) % 16];
    last[j] = z;
    if (!x.down(j)) {
      r.rise |= z;
      ++h;
    } else
      --h;
    assert(0 <= h && h <= 13);
    x.swap(j, (j + 1) % 16, j % 8);
    labels[i] = x.slot[j % 8];
    W v = modrow[labels[i]];
    if (nonempty[labels[i]])
      live |= z;
    U dep = reduce(v, z, true);
    if (dep) {
      safely |= dep;
      assert(total < 3);
      Y[total++] = dep;
    }
  }
  assert(h == level && total == 3 && r.a[0] == 0 && !(safely >> (L - 1)));
  if (!r.seam)
    return;
  U trit[27] = {};
  U binary_safe = safely;
  if (third && !relations(labels, trit, safely))
    return;
  r.safe = safely;
  int must = L - __builtin_popcountll(safely);
  ++singles[must];
  minMandatory = min(must, minMandatory);
  for (int i = 0; i < L; ++i)
    if ((safely >> i & 1) && first[i].size() < 12)
      first[i].push_back(words.size());
  // Minimum binary read price, allowing a duplicate. At each surviving
  // support, pay twice for every observation in no binary relation.
  U dep[8] = {};
  for (int a = 1; a < 8; ++a)
    for (int j = 0; j < 3; ++j)
      if (a >> j & 1)
        dep[a] ^= Y[j];
  auto inspect = [&](U kept) {
    int size = __builtin_popcountll(kept);
    U support = 0;
    int count = 0;
    for (U subset : dep)
      if (!(subset & ~kept)) {
        ++count;
        support |= subset;
      }
    if (count != (1 << (size - 30)))
      return;
    if (third) {
      U ok = 0;
      int num = 0;
      for (U subset : trit)
        if (!(subset & ~kept)) {
          ++num;
          ok |= subset;
        }
      if (num != (size == 30 ? 1 : size == 31 ? 3 : 9))
        return;
      support &= ok;
    }
    int fee = size + __builtin_popcountll(kept & ~support);
    if (fee < bestcost) {
      bestcost = fee;
      purchase = full(r);
      purchaseKeep = kept;
      bestcount = 0;
    }
    if (fee == bestcost)
      ++bestcount;
  };
  assert(__builtin_popcountll(live) <= 32);
  inspect(live);
  if (__builtin_popcountll(live) > 30) {
    // A 30-element support costs 60 and cannot improve the full list.
    for (U e = safely & live; e; e &= e - 1)
      inspect(live ^ (e & -e));
  }
  U lookup[16] = {};
  for (int j = 0; j < 16; ++j) {
    if (!x.down(j) && h == 13)
      continue;
    W cut = r.seam & ~(1u << j);
    if (!cut)
      continue;
    ++feasible;
    W mask = x.slot[j % 8] ^ x.site[j] ^ x.site[(j + 1) % 16];
    U ext = reduce(modrow[mask], 0, false);
    for (W c = cut; c; c &= c - 1)
      lookup[__builtin_ctz(c)] |= binary_safe | ext;
    x.swap(j, (j + 1) % 16, j % 8);
    // h is odd and cap is 13. After this legal extra step it is even
    // and at most 12. The next step therefore fits the height cap.
    for (int k = 0; k < 16; ++k) {
      W seam2 = cut & ~(1u << k);
      if (!seam2)
        continue;
      ++pairsTested;
      W hit = x.slot[k % 8] ^ x.site[k] ^ x.site[(k + 1) % 16];
      U y = reduce(modrow[hit], 0, false);
      if ((binary_safe | ext | y) == ALL) {
        ++pairsHit;
        if (savedPairs.size() < 24)
          savedPairs.emplace_back(seam2, full(r) + char(j) + char(k));
      }
    }
    x.swap(j, (j + 1) % 16, j % 8);
    if ((ext | binary_safe) == ALL) {
      ++more;
      if (sample34.empty()) {
        sample34 = full(r) + char(j);
        sampleSeam = cut;
      }
    }
  }
  for (U q : lookup)
    delayed = max(delayed, __builtin_popcountll(q));
  words.push_back(r);
}

struct Pointer {
  int id;
  U mask;
};
static string prefix, deep;
static W walls;
static unordered_map<U, W> visited;
static long long visits[34];
static bool early;

static void walk(const vector<Pointer> &types, W available) {
  if (!available)
    return;
  const auto &[id, mask] = types.front();
  U key = (U(id) << L) | mask;
  W &old = visited[key];
  available &= ~old;
  if (!available)
    return;
  old |= available;
  ++visits[prefix.size()];
  if (prefix.size() > deep.size()) {
    deep = prefix;
    walls = available;
  }
  if (prefix.size() >= 32)
    return;
  vector<Pointer> next[16];
  W any[16] = {}, deletable[16] = {}, all = 0;
  for (const auto &[idx, done] : types) {
    const Word &r = words[idx];
    for (U todo = ALL ^ done; todo; todo &= todo - 1) {
      int k = __builtin_ctzll(todo);
      if (r.before[k] & ~done)
        continue;
      U z = U(1) << k;
      if ((r.rise & z) && r.peakAt(done) == 13)
        continue;
      int edge = r.a[k];
      if (prefix.empty() && edge != 0)
        continue;
      next[edge].push_back({idx, done | z});
      any[edge] |= r.seam;
      if ((r.safe & z) && (r.seam & available & ~deletable[edge]) &&
          r.finish(done | z)) {
        deletable[edge] |= r.seam;
        all |= r.seam;
      }
    }
  }
  if (!(all & available))
    return;
  for (int x = 0; x < 16; ++x) {
    W remaining = available & any[x] & (early ? all : deletable[x]);
    if (!remaining)
      continue;
    prefix += char(x);
    walk(next[x], remaining);
    prefix.pop_back();
  }
}

static void proof(bool upfront) {
  early = upfront;
  deep.clear();
  visited.clear();
  walls = 0;
  for (auto &z : visits)
    z = 0;
  vector<Pointer> start;
  for (int i = 0; i < int(words.size()); ++i)
    start.push_back({i, 0});
  walk(start, RING);
  printf("limit %d %u", int(upfront), walls);
  show(deep);
  printf("layers");
  for (int i = 0; i <= int(deep.size()); ++i)
    printf(" %lld", visits[i]);
  puts("");
  W seam = walls & -walls;
  for (int i = 0; i < int(deep.size()); ++i) {
    int took = 0;
    for (const auto &q : start) {
      const auto &r = words[q.id];
      if (!(r.seam & seam))
        continue;
      for (U todo = ALL ^ q.mask; todo; todo &= todo - 1) {
        int k = __builtin_ctzll(todo);
        if ((r.before[k] & ~q.mask) || !(r.safe >> k & 1))
          continue;
        if (!early && r.a[k] != deep[i])
          continue;
        U used = q.mask | (U(1) << k);
        if (r.peakAt(used) > 13)
          continue;
        string w = deep.substr(0, i) + char(r.a[k]);
        if (!r.finish(used, &w))
          continue;
        printf("fork %d %d", int(upfront), i);
        show(w);
        ++took;
      }
      if (took >= 8)
        break;
    }
    assert(took);
    vector<Pointer> step;
    for (const auto &q : start) {
      const auto &r = words[q.id];
      for (int j = 0; j < L; ++j) {
        if ((q.mask >> j & 1) || r.a[j] != deep[i])
          continue;
        if (!(r.before[j] & ~q.mask))
          step.push_back({q.id, q.mask | (U(1) << j)});
        break;
      }
    }
    start.swap(step);
  }
  for (const auto &q : start) {
    const auto &r = words[q.id];
    if (!(r.seam & seam))
      continue;
    string w = deep;
    if (r.finish(q.mask, &w)) {
      printf("normal %d", int(upfront));
      show(w);
      break;
    }
  }
}

int main(int argc, char **) {
  third = argc > 1;
  int N;
  assert(scanf("%d%d%d", &m, &d, &N) == 3 && m == 8 && d == 30);
  n = 2 * m;
  int x;
  for (int i = 0; i < 30; ++i)
    assert(scanf("%d", &x) == 1);
  for (int k = 0; k < N; ++k) {
    int s;
    assert(scanf("%d", &s) == 1);
    for (int i = 0; i < 30; ++i) {
      assert(scanf("%d", &x) == 1);
      if (x)
        nonempty[s] = true;
      if ((x % 3 + 3) % 3 == 1)
        ternary[s].positive |= U(1) << i;
      if ((x % 3 + 3) % 3 == 2)
        ternary[s].negative |= U(1) << i;
      if (x % 2)
        modrow[s] |= 1u << i;
    }
  }
  char flag[16];
  while (scanf("%15s", flag) == 1 && string(flag) == "found") {
    int t, h;
    assert(scanf("%d%d", &t, &h) == 2 && t == L);
    Word r{};
    for (auto &v : r.a) {
      assert(scanf("%d", &x) == 1 && x >= 0 && x < n);
      v = x;
    }
    addWord(r, h);
  }
  assert(!words.empty());
  printf("totals %zu %d %lld %d %d %lld\n", words.size(), minMandatory,
         feasible, more, bestcost, bestcount);
  printf("pairs %lld %lld\n", pairsTested, pairsHit);
  for (auto &[seam2, s] : savedPairs) {
    printf("two %u", seam2);
    show(s);
  }
  printf("delay %d\n", delayed);
  printf("hist");
  for (auto v : singles)
    printf(" %lld", v);
  puts("");
  printf("purchase %llu", purchaseKeep);
  show(purchase);
  if (more) {
    printf("extra %u", sampleSeam);
    show(sample34);
  }
  for (int k = 0; k < L; ++k)
    for (int j : first[k]) {
      printf("loss %d %u", k, words[j].seam);
      show(full(words[j]));
    }
  fflush(stdout);
  proof(false);
  proof(true);
}
