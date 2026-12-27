// Forward price search for the LIV public book. Caller supplies sorted
// (assigned value, address length, original row offset) triples.
#include <algorithm>
#include <bit>
#include <cstdint>
#include <cstdlib>
#include <utility>
#include <vector>

using namespace std;

struct Choice {
  int16_t slot = -1;
  int16_t cost = 0;
  int16_t ties = 1;
  int16_t nearest = 0;
};
static_assert(sizeof(Choice) == 8);

static int ordinary(int d, int e, int escape) {
  if (e == 1)
    return d ? 2 * bit_width(unsigned(2 * abs(d) - (d > 0))) : 1;
  return 1 + 2 * bit_width(unsigned(abs(d))) + escape;
}

extern "C" void price(const uint8_t *src, int n, int k, const int *rows, int e,
                      int m, const int *names, const int *depths, Choice *out) {
  // All values are <2^22. |d| >= 2^16 cannot compete with 32 literal bits.
  const int maximum = rows[3 * k - 3];
  int minimum = 33;
  vector<int16_t> lookup(e == 2 ? 98304 : 0, -1);
  for (int i = 0; i < k; ++i) {
    minimum = min(minimum, rows[3 * i + 1]);
    if (rows[3 * i] < int(lookup.size()))
      lookup[rows[3 * i]] = i;
  }
  const int escape = e == 2 ? depths[m] : 0;
  vector<int> named(65536, -1);
  if (e == 2)
    for (int j = 0; j < m; j++)
      named[32768 + names[j]] = depths[j];
  auto lower = [&](int v) {
    int l = 0, r = k;
    while (l < r) {
      int mid = (l + r) / 2;
      if (rows[3 * mid] < v)
        l = mid + 1;
      else
        r = mid;
    }
    return l;
  };
  auto solve = [&](int x, int b) {
    Choice best;
    best.cost = best.nearest = 1 + b;
    int split = lower(x);
    int near = split == k || (split &&
                              x - rows[3 * (split - 1)] <= rows[3 * split] - x)
                   ? split - 1
                   : split;
    pair<int, int> key{-1, -1}; // literal wins equal costs
    auto offer = [&](int i, int extra) {
      int v = rows[3 * i], cost = 1 + rows[3 * i + 1] + extra;
      if (i == near && cost < best.nearest)
        best.nearest = cost;
      if (cost > best.cost)
        return;
      pair<int, int> rank{abs(v - x), v};
      if (cost < best.cost)
        best.ties = 0;
      if (cost < best.cost || rank < key) {
        best.slot = rows[3 * i + 2];
        key = rank;
      }
      best.cost = cost;
      best.ties++;
    };
    // Include the nearest comparator even if a better fit wins immediately.
    int d = x - rows[3 * near];
    int p = d >= -32768 && d < 32768 ? named[d + 32768] : -1;
    best.nearest = min(1 + b, 1 + rows[3 * near + 1] +
                                  (p >= 0 ? p : ordinary(d, e, escape)));
    if (e == 2)
      for (int j = 0; j < m; j++) {
        if (1 + minimum + depths[j] > best.cost)
          continue;
        int v = x - names[j];
        if (v < 0 || v > maximum)
          continue;
        int i = v < int(lookup.size()) ? lookup[v] : lower(v);
        if (i >= 0 && i < k && rows[3 * i] == v)
          offer(i, depths[j]);
      }
    // Unnamed costs are monotone separately on each side, even for flag.
    for (int s : {-1, 1}) {
      for (int i = split - (s < 0); i >= 0 && i < k; i += s) {
        int delta = x - rows[3 * i];
        int extra = ordinary(delta, e, escape);
        if (1 + minimum + extra > best.cost)
          break;
        if (delta >= -32768 && delta < 32768 && named[delta + 32768] >= 0)
          continue;
        offer(i, extra);
      }
    }
    return best;
  };
  vector<Choice> memo(65536 + 256);
  for (int i = 0; i < n; i++) {
    uint32_t x = 0;
    for (int j = 0; j < 4 && i + j < n; j++) {
      x = (x << 8) + src[i + j];
      if (j == 2)
        continue;
      int b = 8 * (j + 1);
      Choice &a = out[3 * i + (j == 3 ? 2 : j)];
      if (j < 2) {
        Choice &q = memo[x + (j ? 256 : 0)];
        if (!q.cost)
          q = solve(x, b);
        a = q;
      } else if (x > unsigned(maximum + 65536)) {
        a = Choice{};
        a.cost = a.nearest = 33;
      } else
        a = solve(int(x), b);
    }
  }
}

// One mixed suffix table per restart length. Fixed widths consume a raw tail.
extern "C" void plan(int n, const Choice *costs, int *mixed, int64_t *sums) {
  int steps[]{n + 1, 64, 256};
  for (int s = 0; s < 3; s++) {
    int *dp = mixed + 2 * s * n;
    for (int start = 0; start < n; start += steps[s]) {
      int end = min(n, start + steps[s]);
      for (int i = end - 1; i >= start; i--) {
        int z = INT32_MAX;
        for (int j = 2; j >= 0; j--) {
          int t = i + (1 << j);
          if (t > end)
            continue;
          int c = costs[3 * i + j].cost + (j == 2 ? 1 : 2) +
                  (t < end ? dp[2 * t] : 0);
          if (c < z) {
            z = c;
            dp[2 * i + 1] = j;
          }
        }
        dp[2 * i] = z;
      }
      for (int j = 0; j < 4; j++) {
        int step = 1 << j;
        int total = 0;
        if (j == 3)
          total = dp[2 * start];
        else {
          int i = start;
          for (; i + step <= end; i += step)
            total += costs[3 * i + j].cost;
          total += 8 * (end - i);
        }
        sums[8 * s + 2 * j] += (total + 7) / 8;
        sums[8 * s + 2 * j + 1] += total;
      }
    }
  }
}

// Independent byte reader for already validated streams. Expand the complete
// directory-selected chunk on each call, including repetitions, without output
// reuse. Prefix words from the public installation are (bits,width) pairs.
#include <stdexcept>
struct Node {
  int child[2]{-1, -1};
  int symbol = -1;
};
struct BitReader {
  const uint8_t *src;
  int pos, end;
  unsigned get(int n) {
    if (n > end - pos)
      throw runtime_error("truncated");
    unsigned z = 0;
    while (n) {
      int b = pos & 7, t = min(n, 8 - b);
      z = (z << t) | ((src[pos >> 3] >> (8 - b - t)) & ((1u << t) - 1));
      pos += t;
      n -= t;
    }
    return z;
  }
  int64_t delta(bool flag) {
    if (flag && !get(1))
      return 0;
    int n = 0;
    while (!get(1))
      if (++n > 32)
        throw runtime_error("gamma");
    int64_t z = (int64_t(1) << n) + get(n);
    return (z & 1) ? (z >> 1) + flag : -(z >> 1);
  }
};
struct Prefix {
  vector<Node> nodes{Node{}};
  Prefix(int k, const uint32_t *words) {
    nodes.reserve(2 * k + 1);
    for (int i = 0; i < k; i++) {
      int v = 0;
      for (int j = int(words[2 * i + 1]) - 1; j >= 0; j--) {
        int bit = (words[2 * i] >> j) & 1;
        if (nodes[v].child[bit] < 0) {
          nodes[v].child[bit] = int(nodes.size());
          nodes.emplace_back();
        }
        v = nodes[v].child[bit];
      }
      nodes[v].symbol = i;
    }
  }
  int read(BitReader &r) const {
    int v = 0;
    while (nodes[v].symbol < 0) {
      v = nodes[v].child[r.get(1)];
      if (v < 0)
        throw runtime_error("address");
    }
    return nodes[v].symbol;
  }
};

extern "C" int64_t cold_reads(const uint8_t *src, int n, int block,
                              const int *offsets, int count, const int *cuts,
                              int mode, int k, const uint32_t *words,
                              const int *values, int m, const uint32_t *errors,
                              const int *names, uint8_t *output) {
  try {
    Prefix addr(k, words), fitted(m + 1, errors);
    int e = mode / 4 % 3, w = mode % 4;
    vector<uint8_t> buf(block);
    int64_t total = 0;
    for (int j = 0; j < count; j++) {
      int i = offsets[j] / block;
      int len = min(block, n - i * block);
      total += len;
      BitReader r{src, 8 * cuts[i], 8 * cuts[i + 1]};
      for (int p = 0; p < len;) {
        int z = w == 3 ? (!r.get(1) ? 4 : r.get(1) ? 1 : 2) : (1 << w);
        if (p + z > len) {
          if (w == 3)
            return -1;
          while (p < len)
            buf[p++] = r.get(8);
          break;
        }
        int64_t x;
        if (!r.get(1))
          x = r.get(8 * z);
        else {
          x = values[addr.read(r)];
          int symbol = e == 2 ? fitted.read(r) : m;
          x += symbol < m ? names[symbol] : r.delta(e == 1);
          if (x < 0 || x >= (int64_t(1) << (8 * z)))
            return -2;
        }
        for (int l = z - 1; l >= 0; l--)
          buf[p++] = x >> (8 * l);
      }
      if (r.end - r.pos >= 8 || r.get(r.end - r.pos))
        return -3;
      output[j] = buf[offsets[j] % block];
    }
    return total;
  } catch (const exception &) {
    return -4;
  }
}
