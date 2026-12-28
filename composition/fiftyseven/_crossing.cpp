// Extend a given open prefix. Binary rank and support of its relation space
// evolve together. All marked repair claims are subsequently checked over Z.
#define main UNUSED_closing_driver
#include "_closing.cpp"
#undef main
#include <array>
#include <map>
#include <string>
#include <vector>
using namespace std;
using U = unsigned long long;
struct Prefix {
  Front x;
  W r[30], who[30], covered;
  int rank;
  int append(W mask) {
    W v = modrow[mask], z = 0;
    while (v) {
      int j = __builtin_ctz(v);
      if (!r[j]) {
        r[j] = v;
        who[j] = z ^ (1u << rank);
        ++rank;
        return j;
      }
      z ^= who[j];
      v ^= r[j];
    }
    covered |= z;
    return -1;
  }
};
static Prefix current;
static I steps, allowance;
static string suffixPath;
static int successes;
static vector<pair<W, string>> wins;
static bool insured;
static W looking;
static bool several;
static string stem;
static int exactRow[65536][30];
static map<int, long long> rejections;

static bool passes(const string &w) {
  int t = int(w.size());
  assert(t <= 40);
  Front g;
  g.start();
  W supply[40] = {};
  for (int a = 0; a < t; ++a) {
    int i = w[a];
    g.swap(i, (i + 1) % 16, i % 8);
    supply[a] = g.slot[i % 8];
  }
  for (int p : {3, 5, 7, 11, 13, 17, 19, 23, 29, 31}) {
    int A[30][70] = {};
    int rank = 0;
    U hit = 0;
    for (int a = 0; a < t; ++a) {
      int v[70] = {};
      for (int j = 0; j < 30; ++j)
        v[j] = (exactRow[supply[a]][j] % p + p) % p;
      v[30 + a] = 1;
      bool stored = false;
      for (int i = 0; i < 30; ++i)
        if (v[i]) {
          if (!A[i][i]) {
            int u = 1;
            while (u * v[i] % p != 1)
              ++u;
            for (int j = i; j < 30 + t; ++j)
              A[i][j] = (v[j] * u) % p;
            ++rank;
            stored = true;
            break;
          }
          int u = p - v[i];
          for (int j = i; j < 30 + t; ++j)
            v[j] = (v[j] + u * A[i][j]) % p;
        }
      if (!stored)
        for (int j = 0; j < t; ++j)
          if (v[30 + j])
            hit |= U(1) << j;
    }
    if (rank < 30 || hit != (U(1) << t) - 1) {
      ++rejections[p];
      return false;
    }
  }
  return true;
}

static bool visitMore(int left, W possible, W sleep) {
  if (++steps > allowance)
    return true;
  if (current.rank == 30 && (!insured || current.covered == (1u << 30) - 1) &&
      (!several || passes(stem + suffixPath))) {
    wins.emplace_back(possible, suffixPath);
    if (looking) {
      looking &= ~possible;
      return !looking;
    }
    if (int(wins.size()) == successes)
      return true;
    return false;
  }
  if (left < 30 - current.rank + int(insured))
    return false;
  Front &x = current.x;
  W choices = 65535 & ~sleep;
  while (choices) {
    int i = __builtin_ctz(choices), j = (i + 1) % 16, h = i % 8;
    choices &= choices - 1;
    W rest = possible & ~(1u << i);
    if (!rest)
      continue;
    int direction = x.down(i) ? -1 : 1;
    if (x.length + direction > cap)
      continue;
    W old = current.covered;
    int pivot = current.append(x.slot[h] ^ x.site[i] ^ x.site[j]);
    if (pivot < 0 && left == 30 - current.rank + int(insured) &&
        current.rank < 30) {
      current.covered = old;
      continue;
    }
    x.swap(i, j, h);
    x.length += direction;
    suffixPath += char(i);
    W keep = sleep & ~adjacent[i];
    if (x.length == cap) {
      for (W r = keep; r; r &= r - 1) {
        int f = __builtin_ctz(r);
        if (!x.down(f))
          keep ^= 1u << f;
      }
    }
    bool done = visitMore(left - 1, rest, keep);
    suffixPath.pop_back();
    x.length -= direction;
    x.swap(i, j, h);
    if (pivot >= 0) {
      current.r[pivot] = current.who[pivot] = 0;
      --current.rank;
    }
    current.covered = old;
    if (done)
      return true;
    sleep |= 1u << i;
  }
  return false;
}

struct Group {
  W cuts = 0;
  string representative;
  map<W, int> choice;
};
using Key = pair<array<int, 16>, vector<W>>;

static Key prepare(const string &w, int k, int lost = -1,
                   bool physical = true) {
  current = Prefix{};
  Front &x = current.x;
  x.start();
  Key key;
  for (int t = 0; t < k; ++t) {
    int i = (unsigned char)w[t];
    assert(i < 16);
    x.length += x.down(i) ? -1 : 1;
    assert(0 <= x.length && (!physical || x.length <= cap));
    x.swap(i, (i + 1) % 16, i % 8);
    if (t != lost) {
      current.append(x.slot[i % 8]);
      key.second.push_back(several ? x.slot[i % 8] : modrow[x.slot[i % 8]]);
    }
  }
  sort(key.second.begin(), key.second.end());
  for (int i = 0; i < 16; ++i)
    key.first[i] = x.p[i];
  return key;
}

static void loadBoard() {
  int N;
  assert(scanf("%d%d%d", &m, &d, &N) == 3 && m == 8 && d == 30);
  n = 2 * m;
  int a;
  for (int j = 0; j < d; ++j)
    assert(scanf("%d", &a) == 1);
  for (int i = 0; i < N; ++i) {
    int s;
    assert(scanf("%d", &s) == 1);
    for (int j = 0; j < d; ++j) {
      assert(scanf("%d", &a) == 1);
      exactRow[s][j] = a;
      if (a % 2)
        modrow[s] |= 1u << j;
    }
  }
  for (int i = 0; i < n; ++i)
    adjacent[i] = (1u << i) | (1u << ((i + 1) % n)) |
                  (1u << ((i + n - 1) % n)) | (1u << ((i + m) % n));
}
#ifndef EXTEND_ONLY
int main() {
  loadBoard();
  int a, b;
  vector<pair<string, W>> words;
  assert(scanf("%d", &b) == 1);
  for (int j = 0; j < b; ++j) {
    string w;
    W event;
    int len;
    assert(scanf("%d%u", &len, &event) == 2);
    for (int i = 0; i < len; ++i) {
      assert(scanf("%d", &a) == 1 && a >= 0 && a < n);
      w += char(a);
    }
    words.emplace_back(w, event);
  }
  int k, fee, mode;
  while (scanf("%d%d%d%d%lld%d", &k, &fee, &mode, &cap, &allowance,
               &successes) == 6) {
    insured = mode != 1;
    several = mode == 2;
    rejections.clear();
    int lost = insured ? -1 : k - 1;
    map<Key, Group> classes;
    for (int i = 0; i < b; ++i) {
      const auto &[w, cuts] = words[i];
      assert(int(w.size()) >= k);
      auto &g = classes[prepare(w, k, lost)];
      g.representative = w;
      g.cuts |= cuts;
      for (W z = cuts; z; z &= z - 1)
        g.choice[z & -z] = i;
    }
    steps = 0;
    wins.clear();
    int tried = 0;
    for (const auto &[key, g] : classes) {
      ++tried;
      prepare(g.representative, k, lost);
      stem = g.representative.substr(0, k);
      size_t last = wins.size();
      bool reached = visitMore(fee - k, g.cuts, 0);
      for (size_t j = last; j < wins.size(); ++j) {
        auto &[M, u] = wins[j];
        W low = M & -M;
        printf("win %d %u", g.choice.at(low), low);
        for (int s : u)
          printf(" %d", s);
        puts("");
      }
      if (reached)
        break;
    }
    if (several)
      for (auto [p, z] : rejections)
        printf("reject %d %lld\n", p, z);
    printf("result %d %d %d %zu %d %lld %zu %s\n", k, fee, mode, classes.size(),
           tried, steps, wins.size(),
           steps > allowance               ? "limit"
           : int(wins.size()) == successes ? "hit"
                                           : "complete");
    fflush(stdout);
  }
}
#endif
