// One unit of uninterrupted preview, first on the single-byte grammar.
// y is revealed before choosing a label for x. No component of the
// rival's vector is individually observable in the hidden-state game.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <immintrin.h>
#include <vector>

namespace {
constexpr int N = 32, J = 10, P = 64;
struct Row {
  __m256i r;
  explicit Row(int t = 0) : r(_mm256_set1_epi8(t)) {}
  explicit Row(__m256i t) : r(t) {}
  unsigned char &at(int j) { return reinterpret_cast<unsigned char *>(&r)[j]; }
  bool le(Row t) const {
    return _mm256_testz_si256(_mm256_subs_epu8(r, t.r), _mm256_set1_epi8(-1));
  }
  Row join(Row t) const { return Row(_mm256_max_epu8(r, t.r)); }
  Row meet(Row t) const { return Row(_mm256_min_epu8(r, t.r)); }
  Row shift(int h) const { return Row(_mm256_add_epi8(r, Row(h).r)); }
  bool operator<(const Row &t) const { return std::memcmp(&r, &t.r, 32) < 0; }
  bool operator==(const Row &t) const { return std::memcmp(&r, &t.r, 32) == 0; }
};
using Set = std::vector<Row>;
using Bank = std::vector<Set>;
int n, X, A[N][J], C[P][N][J], D[N][N];
Row lo[J], hi[J], add[P][J];
std::vector<int> acts[P][N];
long long ops = 0;
int read() {
  int i;
  if (std::scanf("%d", &i) != 1)
    std::abort();
  return i;
}
void setup() {
  n = read();
  X = read();
  assert((n == 16 || n == 24) && X >= 1 && X <= P);
  for (int i = 0; i < n; i++)
    for (auto &u : A[i]) {
      u = read();
      assert(0 <= u && u < n);
    }
  for (int x = 0; x < X; x++) {
    read();
    for (int i = 0; i < n; i++)
      for (auto &v : C[x][i]) {
        v = read();
        assert(3 <= v && v <= 15);
      }
  }
  // Exact upper bound for replaying the same sequence of labels.
  for (int s = 0; s < 3; s++)
    for (int x = 0; x < X; x++)
      for (int i = 0; i < n; i++)
        for (int b = 0; b < n; b++)
          for (int j = 0; j < J; j++)
            D[i][b] = std::max(D[i][b],
                               C[x][i][j] - C[x][b][j] + D[A[i][j]][A[b][j]]);
  for (int x = 0; x < X; x++)
    for (int i = 0; i < n; i++)
      for (int b = 0; b < n; b++)
        for (int j = 0; j < J; j++)
          assert(D[i][b] <= 6 &&
                 D[i][b] >= C[x][i][j] - C[x][b][j] + D[A[i][j]][A[b][j]]);
  for (int j = 0; j < J; j++)
    for (int i = 0; i < n; i++) {
      int t = A[i][j];
      lo[j].at(i) = t < 16 ? t : 128;
      hi[j].at(i) = t >= 16 ? t - 16 : 128;
    }
  for (int x = 0; x < X; x++)
    for (int i = 0; i < n; i++)
      for (int j = 0; j < J; j++) {
        bool keep = true;
        for (int k = 0; k < J; k++)
          if (j != k && (k < j || C[x][i][k] < C[x][i][j]) &&
              C[x][i][k] + D[A[i][k]][A[i][j]] <= C[x][i][j])
            keep = false;
        if (keep)
          acts[x][i].push_back(j);
      }
}
bool covered(const Set &v, Row w) {
  for (auto u : v)
    if (u.le(w))
      return true;
  return false;
}
void put(Set &v, Row y, bool reveal = false) {
  if (reveal && !v.empty()) {
    v.front() = v.front().meet(y);
    return;
  }
  ops += v.size();
  if (covered(v, y))
    return;
  auto it = std::remove_if(v.begin(), v.end(), [&](Row z) { return y.le(z); });
  v.erase(it, v.end());
  v.push_back(y);
}
Set joint(const Set &u, const Set &v) {
  Set r, p, q;
  for (auto a : u)
    if (covered(v, a))
      r.push_back(a);
    else
      p.push_back(a);
  for (auto b : v)
    if (covered(u, b))
      put(r, b);
    else
      q.push_back(b);
  for (auto a : p)
    for (auto b : q)
      put(r, a.join(b));
  return r;
}
int advance(Bank &u, int nleft, int kind, int scale, int charge) {
  Bank out(u.size());
  int anchor = 16 * scale;
  Row mask{};
  for (int j = 0; j < n; j++)
    mask.at(j) = 255;
  int low = 255, high = 0, Y = nleft ? X : 1;
  for (int x = 0; x < X; x++) {
    Bank shifts(n * Y);
    for (int i = 0; i < n * Y; i++) {
      for (auto z : u[i]) {
        Row t{};
        auto p = _mm256_permute2x128_si256(z.r, z.r, 0x00);
        auto q = _mm256_permute2x128_si256(z.r, z.r, 0x11);
        for (int j = 0; j < J; j++) {
          auto a = _mm256_shuffle_epi8(p, lo[j].r);
          auto b = _mm256_shuffle_epi8(q, hi[j].r);
          t = t.join(Row(_mm256_add_epi8(_mm256_or_si256(a, b), add[x][j].r)));
        }
        t = Row(_mm256_and_si256(t.r, mask.r));
        put(shifts[i], t);
      }
    }
    for (int a = 0; a < n; a++) {
      Bank choices(Y);
      for (int y = 0; y < Y; y++) {
        auto &v = choices[y];
        for (int j : acts[x][a])
          for (auto t : shifts[n * y + A[a][j]]) {
            auto b = t.shift(scale * C[x][a][j]);
            if (kind == 2)
              b = b.join(Row(anchor + charge));
            b = Row(_mm256_and_si256(b.r, mask.r));
            put(v, b, kind == 1);
          }
      }
      std::sort(choices.begin(), choices.end(),
                [](auto &s, auto &t) { return s.size() < t.size(); });
      Set r = std::move(choices.front());
      for (int j = 1; j < Y; j++) {
        r = joint(r, choices[j]);
        if (ops > 5000000000LL || r.size() > 50000)
          return -10000;
      }
      for (auto t : r)
        for (int b = 0; b < n; b++) {
          low = std::min<int>(low, t.at(b));
          high = std::max<int>(high, t.at(b));
        }
      out[n * x + a] = std::move(r);
    }
  }
  if (kind == 2)
    low = anchor + charge;
  if (low < 0 || low > high || high - low + 31 * scale >= 255)
    return -10000;
  for (auto &r : out) {
    for (auto &v : r)
      v = Row(_mm256_and_si256(v.shift(-low).r, mask.r));
    std::sort(r.begin(), r.end());
  }
  u = std::move(out);
  return low - anchor;
}
void solve(int kind, int scale, int charge, int limit) {
  assert(0 < scale && 31 * scale < 255 && charge >= 0 && charge <= 3 * scale);
  for (int x = 0; x < X; x++)
    for (int j = 0; j < J; j++)
      for (int i = 0; i < n; i++)
        add[x][j].at(i) = scale * (16 - C[x][i][j]);
  Bank u(n * X, Set{Row()});
  std::vector<Bank> history;
  int offset = 0;
  for (int k = 0; k <= limit; k++) {
    int tally = 0, large = 0, value = 0;
    for (int x = 0; x < X; x++) {
      int cur = 256;
      for (auto t : u[n * x])
        cur = std::min<int>(cur, t.at(0));
      value = std::max(value, cur);
      for (int i = 0; i < n; i++) {
        int h = u[n * x + i].size();
        tally += h;
        large = std::max(large, h);
      }
    }
    // Include the phase of a periodic upper envelope in the equality.
    int period = kind > 2 ? kind : 1;
    auto it = history.end();
    for (int h = 1; h < k; h++)
      if ((k - h) % period == 0 && history[h] == u) {
        it = history.begin() + h;
        break;
      }
    int prior = it == history.end() ? -1 : int(it - history.begin());
    std::printf("a %d %d %d %d %d %d\n", k, offset, offset + value, tally,
                large, prior);
    std::fflush(stdout);
    if (prior >= 0)
      return;
    if (tally > 800000 || k == limit)
      break;
    history.push_back(u);
    ops = 0;
    int d = kind <= 2
                ? advance(u, k, kind, scale, charge)
                : advance(u, k, 2, scale, charge - int((k + 1) % period == 0));
    if (d == -10000)
      break;
    offset += d;
  }
  std::printf("limit\n");
}
} // namespace
int main() {
  setup();
  int jobs = read();
  for (int h = 0; h < jobs; h++) {
    int mode = read(), scale = read(), charge = read(), limit = read();
    std::printf("job %d\n", h);
    solve(mode, scale, charge, limit);
  }
}
