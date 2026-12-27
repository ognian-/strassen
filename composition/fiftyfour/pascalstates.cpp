// Read the actual Pascal byte files. No mask, checkpoint state, directory
// offset, expected source or externally decoded positions enter the reader.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <stdexcept>
#include <vector>

using namespace std;
namespace {
void require(bool ok) {
  if (!ok)
    throw invalid_argument("invalid Pascal file or trace");
}
enum Metrics {
  Queries,
  Words,
  Comparisons,
  Misses,
  Spans,
  Bytes,
  WordSplits,
  LineSplits,
  Replayed,
  Hits,
  Lookups,
  Scanned,
  Requests,
  Nonzero,
  Ambiguous,
  Worst,
  MetricCount
};
using Ledger = array<int64_t, MetricCount>;
struct Load {
  vector<int> prev, next;
  int start = -1, last = -1, live = 0;
  Ledger data{};
  explicit Load(int n) : prev(n / 64 + 1, -2), next(n / 64 + 1, -1) {}
  void touch(int x) {
    if (x == start)
      return;
    if (prev[x] == -2) {
      data[Misses]++;
      if (live == 64) {
        int p = prev[last];
        prev[last] = -2;
        last = p;
        next[last] = -1;
      } else {
        if (!live)
          last = x;
        ++live;
      }
    } else {
      int p = prev[x], q = next[x];
      next[p] = q;
      if (q < 0)
        last = p;
      else
        prev[q] = p;
    }
    prev[x] = -1;
    next[x] = start;
    if (start >= 0)
      prev[start] = x;
    start = x;
  }
  void charge(int p, int len) {
    if (!len)
      return;
    int end = p + len - 1;
    ++data[Spans];
    data[Bytes] += len;
    data[Words] += 1 + end / 8 - p / 8;
    data[WordSplits] += (p / 8 != end / 8);
    data[LineSplits] += (p / 64 != end / 64);
    for (int j = p / 64; j <= end / 64; ++j)
      touch(j);
  }
};

uint64_t choose(int n, int r) {
  if (n < r || r < 0)
    return 0;
  uint64_t z = 1;
  for (int j = 1; j <= r; ++j)
    z = z * (n + 1 - j) / j;
  return z;
}
int centered(int x, int w) {
  int mid = 1 << (w - 1);
  return ((x + mid) & (2 * mid - 1)) - mid;
}
int shift(int y, int q) {
  if (!q)
    return 0;
  const int d = 1 << (q - 1);
  return (y < 0 ? -1 : 1) * ((abs(y) + d / 2) / d);
}
int predictor(int x, int y) {
  int best = 0, cost = abs(x);
  for (int q = 1; q <= 7; ++q) {
    int t = abs(centered(x + shift(y, q), 10));
    if (t < cost)
      cost = t, best = q;
  }
  return best;
}
struct Meta {
  int offset, u, v, state;
  int width() const { return u + v; }
};
struct File {
  const uint8_t *src;
  int size, a, b, n, k, step, idx, states, policy;
  bool compact, predicted, replay, infer;
  uint64_t mask = 0;
  int fixed = -1;
  bool own = false, backward = false;
  int prior = -1, saved = 0;
  Load load;
  vector<uint8_t> loaded;

  int number(int p, int bytes) const {
    require(p >= 0 && p + bytes <= size);
    int out = 0;
    for (int i = 0; i < bytes; ++i)
      out |= int(src[p + i]) << (8 * i);
    return out;
  }
  Meta meta(int j) {
    require(j >= 0 && j < k);
    int p = idx + j * step;
    load.charge(p, step);
    int uv = src[p + 2];
    Meta rec{8 + 8 * number(p, 2), uv >> 4, uv & 15,
             compact ? 0 : src[p + 3] & 7};
    require(rec.offset < idx && rec.u && rec.u <= 12 && rec.v && rec.v <= 12);
    return rec;
  }
  pair<int, int> fields(int base, int pos, int u, int v) {
    int p = base + pos / 8, bits = pos % 8, count = (bits + u + v + 7) / 8;
    require(p + count <= idx);
    load.charge(p, count);
    int z = number(p, count) >> bits;
    return {centered(z, u), centered(z >> u, v)};
  }
  int start(int j) const {
    if (a == b)
      return a * j;
    return j * a + (b - a) * popcount(mask & ((1ULL << j) - 1));
  }
  int length(int j) const {
    if (j + 1 == k)
      return n - start(j);
    return (a < b && (mask >> j & 1)) ? b : a;
  }
  pair<int, int> raw(const Meta &d, int h, int r) {
    require(r >= 0 && r < h);
    auto [x, y] = fields(d.offset, r * d.width(), d.u, d.v);
    if (x != -(1 << (d.u - 1)))
      return {x, y};
    int ordinal = y & ((1 << d.v) - 1);
    require(ordinal < h);
    return fields(d.offset, h * d.width() + 22 * ordinal, 10, 12);
  }
  // Recover the boundary rank's equivalent bit mask directly from payloads.
  void recover_flags() {
    Meta here = meta(0);
    for (int j = 0; j < k - 1; ++j) {
      Meta next = meta(j + 1);
      int words = (next.offset - here.offset) / 8;
      int w = here.width();
      require((b - a) * w >= 64 && words * 64 >= a * w);
      if (64 * words >= b * w) {
        int max_short = (a * w + 22 * min(a, 1 << here.v) + 63) / 64;
        bool is_long = words > max_short;
        if (!is_long) {
          // The last escaped primary reports the exact count, by its ordinal.
          int need = 1 + (64 * (words - 1) - a * w) / 22;
          require(need > 0 && need <= a);
          ++load.data[Ambiguous];
          load.data[Worst] += a - need + 1;
          int exceptions = 0;
          if (backward) {
            for (int i = a - 1; i >= need - 1; --i) {
              ++load.data[Scanned];
              auto [x, y] = fields(here.offset, i * w, here.u, here.v);
              if (x == -(1 << (here.u - 1))) {
                exceptions = 1 + (y & ((1 << here.v) - 1));
                break;
              }
            }
          } else {
            for (int i = 0; i < a; ++i) {
              ++load.data[Scanned];
              auto x = fields(here.offset, i * w, here.u, here.v).first;
              exceptions += x == -(1 << (here.u - 1));
            }
          }
          is_long = exceptions < need;
        }
        mask |= uint64_t(is_long) << j;
      }
      here = next;
    }
  }
  void restore(int count, uint64_t rank) {
    int r = 0;
    for (; r < k; ++r) {
      int tail = n - a * (k - 1) - (b - a) * r;
      if (tail < 1 || tail > b)
        continue;
      auto c = choose(k - 1, r);
      if (rank < c)
        break;
      rank -= c;
    }
    require(r < k && count > 0);
    int j = k - 2;
    for (int i = r; i; --i) {
      while (j >= 0 && choose(j, i) > rank)
        --j;
      require(j >= 0);
      rank -= choose(j, i);
      mask |= 1ULL << j;
      --j;
    }
    require(rank == 0);
  }
  File(const uint8_t *data, int m, int how)
      : src(data), size(m), policy(how), load(m) {
    backward = policy >= 4;
    policy %= 4;
    load.charge(0, 8);
    a = number(0, 2);
    b = number(2, 2);
    n = number(4, 2);
    k = number(6, 1);
    int version = number(7, 1);
    compact = version & 1;
    predicted = version & 6;
    if ((version & 6) == 6) {
      own = version & 8;
      if (!own)
        fixed = version >> 5;
    }
    replay = version & 8;
    infer = version & 16;
    require(a > 0 && a <= b && b <= n && k > 0 && (a == b || k <= 48));
    step = compact ? 3 : 4;
    uint64_t C = 1;
    if (a < b) {
      C = 0;
      for (int i = 0; i < k; ++i) {
        int tail = n - a * (k - 1) - (b - a) * i;
        if (tail > 0 && tail <= b)
          C += choose(k - 1, i);
      }
    }
    require(C);
    int bits = bit_width(C - 1);
    int rbytes = (bits + 7) / 8;
    int sbytes = compact && predicted && !replay && fixed < 0
                     ? (3 * (k - 1) + 7) / 8
                     : 0;
    states = size - sbytes;
    idx = states - k * step - (compact && !infer ? rbytes : 0);
    require(idx > 8 && idx % 8 == 0);
    if (a < b) {
      if (infer)
        recover_flags();
      else {
        uint64_t rank = 0;
        if (compact) {
          int p = idx + k * step;
          load.charge(p, rbytes);
          for (int i = 0; i < rbytes; ++i)
            rank |= uint64_t(src[p + i]) << (8 * i);
        } else {
          int w = predicted && !own && fixed < 0 ? 5 : 8;
          for (int i = 0; i * w < bits; ++i) {
            int p = idx + i * step + 3;
            load.charge(p, 1);
            rank |= uint64_t(src[p] >> (8 - w)) << (i * w);
          }
        }
        require(rank < C);
        restore(k, rank);
      }
    }
    require(length(k - 1) > 0 && length(k - 1) <= b);
    if (policy == 2) {
      require(sbytes);
      load.charge(states, sbytes);
      loaded.assign(src + states, src + size);
    }
  }
  int lookup(int j, Meta here) {
    ++load.data[Requests];
    if (fixed >= 0)
      return fixed;
    if (!compact && !own)
      return here.state;
    if (policy == 1 && prior == j) {
      ++load.data[Hits];
      return saved;
    }
    int q;
    if (replay) {
      ++load.data[Replayed];
      int h = length(own ? j : j - 1);
      auto [x, y] = raw(own ? here : meta(j - 1), h, h - 1);
      q = predictor(x, y);
    } else {
      ++load.data[Lookups];
      int pos = 3 * (j - 1), p = pos / 8, r = pos % 8;
      int z;
      if (policy == 2) {
        z = loaded[p];
        if (r > 5)
          z += loaded[p + 1] << 8;
      } else {
        load.charge(states + p, 1 + (r > 5));
        z = number(states + p, 1 + (r > 5));
      }
      q = (z >> r) & 7;
    }
    if (policy == 1)
      prior = j, saved = q;
    return q;
  }
  pair<int, int> read(int i) {
    ++load.data[Queries];
    require(i >= 0 && i < n);
    int j = 0;
    if (a == b)
      j = i / a;
    else {
      int hi = k;
      while (j + 1 < hi) {
        ++load.data[Comparisons];
        int mid = (j + hi) / 2;
        if (i < start(mid))
          hi = mid;
        else
          j = mid;
      }
    }
    Meta d = meta(j);
    int r = i - start(j), h = length(j);
    auto [x, y] = raw(d, h, r);
    if (predicted && j && r + 1 < h) {
      int q = lookup(j, d);
      load.data[Nonzero] += q != 0;
      x = centered(x - shift(y, q), 10);
    }
    return {x, y};
  }
};
} // namespace

extern "C" int audit(const uint8_t *src, int size, int policy, int traces,
                     const int *counts, const uint16_t *order, int16_t *decoded,
                     int64_t *totals, uint64_t *flags) {
  try {
    File sweep(src, size, policy);
    *flags = sweep.mask;
    for (int i = 0; i < sweep.n; ++i) {
      auto [x, y] = sweep.read(i);
      decoded[2 * i] = x;
      decoded[2 * i + 1] = y;
    }
    for (int t = 0; t < traces; ++t) {
      File f(src, size, policy);
      require(f.mask == *flags);
      if (!t)
        totals = copy(f.load.data.begin(), f.load.data.end(), totals);
      f.load.data.fill(0);
      for (int u = 0; u < counts[t]; ++u) {
        int i = *order++;
        auto [x, y] = f.read(i);
        require(x == decoded[2 * i] && y == decoded[2 * i + 1]);
      }
      totals = copy(f.load.data.begin(), f.load.data.end(), totals);
    }
    return 0;
  } catch (const invalid_argument &) {
    return 1;
  }
}
