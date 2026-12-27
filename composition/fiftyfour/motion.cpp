// Exact offset / public decoder / alignment search for Campaign LIV.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <vector>

using byte = uint8_t;
using Cost = uint64_t;
constexpr Cost primary = Cost(1) << 32;
constexpr Cost bit = primary + 1;
constexpr int values[] = {2, 3, 5, 7, 11, 13, 17, 19, 23};

struct Input {
  const byte *data, *pred, *step;
  int n, width, count, orientations, policy;
  byte *path;
};

struct Lengths {
  int width[3], cost[3][10], count = 0;

  Lengths(const Input &in, int pos, int end) {
    for (int w : {1, 2, 4}) {
      if ((in.width && w != in.width) || pos + w > end)
        continue;
      uint32_t x = 0;
      for (int k = 0; k < w; k++)
        x = x * 256 + in.data[pos + k];
      const int tag = in.width ? 0 : (w > 1 ? 2 : 1);
      width[count] = w;
      cost[count][0] = tag + 1 + 8 * w;
      for (int j = 1; j <= 9; j++) {
        int64_t d = int64_t(x) - values[j - 1];
        uint64_t z = (d < 0 ? -2 * d - 1 : 2 * d) + 1;
        cost[count][j] = tag + 5 + 2 * std::bit_width(z) - 1 +
                         (in.orientations == 4 ? 2 : 0);
      }
      count++;
    }
  }

  template <int O, bool Reset, class F>
  inline void edges(const Input &in, int s, F visit) const {
    for (int k = 0; k < count; k++) {
      int w = width[k], base = std::countr_zero(unsigned(w)) * 40;
      visit(w, s, cost[k][0], base);
      for (int j = 1; j <= 9; j++) {
        int b = cost[k][j] - (in.pred[s] == j ? 3 : 0);
        for (int o = 0; o < (Reset ? 1 : O); o++) {
          int u = Reset ? 0 : in.step[(s * 9 + j - 1) * O + o];
          visit(w, u, b, base + 4 * j + o);
        }
      }
    }
  }
};

template <int R, int O, bool Reset, bool Coarse = false>
Cost solve(const Input &in, int stride) {
  // When carrying, price every incoming bit residue. When resetting,
  // a shortest bit path separately minimizes both objectives per chunk.
  using Row = std::array<Cost, R>;
  const int states = Reset ? 1 : in.count;
  std::vector<Row> dp((in.n + 1) * states);
  auto at = [&](int pos, int s) -> Row & { return dp[pos * states + s]; };
  auto trace = [&](int start, int s) {
    int stop = std::min(start + stride, in.n);
    int end = stop - (in.width ? (stop - start) % in.width : 0);
    int r = 0;
    for (int p = start; p < end;) {
      Lengths choices(in, p, end);
      int next = -1, nextstate = -1, res = 0;
      choices.edges<O, Reset>(in, s, [&](int w, int u, int b, int code) {
        if (next < 0 && at(p, s)[r] == at(p + w, u)[(r + b) % R] + bit * b) {
          in.path[p] = code;
          next = p + w;
          nextstate = u;
          res = (r + b) % R;
        }
      });
      assert(next > p);
      p = next;
      s = nextstate;
      r = res;
    }
    return s;
  };
  Cost total = 0;
  for (int start = ((in.n - 1) / stride) * stride; start >= 0;
       start -= stride) {
    int stop = std::min(start + stride, in.n);
    int tail = in.width ? (stop - start) % in.width : 0;
    int end = stop - tail;
    for (int s = 0; s < states; s++) {
      Row &row = at(end, s);
      // Before comparing different modes only the minimum file length
      // is required. Round each successor at entry and propagate one
      // scalar per state. Rerun with all eight residues to break ties.
      Cost after = (Coarse ? bit * ((uint32_t(row[0]) + 7) / 8 * 8)
                           : (R == 1 ? 0 : row[0])) +
                   bit * tail * 8;
      for (int r = 0; r < R; r++)
        row[r] = after + primary * ((8 - r) % 8);
    }
    for (int p = end - std::max(1, in.width); p >= start;
         p -= std::max(1, in.width)) {
      Lengths choices(in, p, end);
      for (int s = 0; s < states; s++) {
        Row best;
        best.fill(~Cost(0));
        choices.edges<O, Reset>(in, s, [&](int w, int u, int b, int) {
          const Row &later = at(p + w, u);
          for (int r = 0; r < R; r++)
            best[r] = std::min(best[r], later[(r + b) % R] + bit * b);
        });
        at(p, s) = best;
      }
    }
    if constexpr (Coarse) {
      if (!start)
        total = primary * ((uint32_t(at(0, 0)[0]) + 7) / 8 * 8);
    } else if constexpr (R == 1) {
      Cost m = at(start, 0)[0];
      total += m + primary * ((8 - m) % 8);
      trace(start, 0);
    }
  }
  if constexpr (R == 8) {
    int s = 0;
    for (int start = 0; start < in.n; start += stride)
      s = trace(start, s);
    total = at(0, 0)[0];
  }
  return total;
}

extern "C" Cost price(const byte *data, int n, int width, int stride,
                      int policy, const byte *pred, const byte *step,
                      int states, int orientations, byte *path) {
  Input in{data, pred, step, n, width, states, orientations, policy, path};
  if (policy == 0 && stride && !path) {
    return orientations == 1 ? solve<1, 1, false, true>(in, stride)
                             : solve<1, 4, false, true>(in, stride);
  }
  if (policy == 0 && stride) {
    return orientations == 1 ? solve<8, 1, false>(in, stride)
                             : solve<8, 4, false>(in, stride);
  }
  if (!stride)
    stride = std::max(n, 1);
  if (policy == 2)
    return solve<1, 1, true>(in, stride);
  return orientations == 1 ? solve<1, 1, false>(in, stride)
                           : solve<1, 4, false>(in, stride);
}

// Read a validated body for the independent cold-access trial. A lookup
// materializes the complete containing chunk on bounded access and a
// prefix ending in the requested record on sequential access.
struct Reader {
  const byte *msg;
  int pos;
  uint64_t bits(int n) {
    uint64_t x = 0;
    while (n--) {
      x = 2 * x + ((msg[pos / 8] >> (7 - pos % 8)) & 1);
      pos++;
    }
    return x;
  }
};

int word(const byte *p) {
  return p[0] * 16777216 + p[1] * 65536 + p[2] * 256 + p[3];
}

extern "C" Cost lookup(const byte *msg, const byte *pred, const byte *step,
                       int orientations, const int *accesses, int count,
                       const byte *original) {
  int n = word(msg), policy = msg[5] / 4;
  int stride = std::array{0, 64, 256}[msg[5] % 4];
  int width = std::array{1, 2, 4, 0}[msg[4] % 4];
  int entry = 4 + (policy == 0);
  int base = 6 + (stride ? ((n - 1) / stride) * entry : 0);
  Cost replay = 0;
  for (int k = 0; k < count; k++) {
    int i = accesses[k], block = stride ? i / stride : 0;
    int pos = block * stride, stop = stride ? std::min(pos + stride, n) : n;
    int end = stop - (width ? (stop - pos) % width : 0);
    const byte *checkpoint = msg + 6 + std::max(block - 1, 0) * entry;
    int s = block && !policy ? checkpoint[4] : 0;
    Reader r{msg + base + (block ? word(checkpoint) : 0), 0};
    while (pos < stop && (stride || pos <= i)) {
      int w = width;
      if (!w)
        w = !r.bits(1) ? 1 : (r.bits(1) ? 4 : 2);
      int64_t x;
      if (pos >= end) {
        w = stop - pos;
        x = r.bits(8 * w);
      } else if (!r.bits(1))
        x = r.bits(8 * w);
      else {
        int j = pred[s];
        if (r.bits(1)) {
          int rank = r.bits(3) + 1;
          j = rank + (rank >= j);
        }
        int shift = 0;
        while (!r.bits(1))
          shift++;
        int64_t z = (int64_t(1) << shift) + r.bits(shift);
        x = values[j - 1] + ((z & 1) ? z / 2 : -(z / 2));
        int o = orientations == 4 ? r.bits(2) : 0;
        s = policy == 2 ? 0 : step[(s * 9 + j - 1) * orientations + o];
      }
      for (int j = w - 1; j >= 0; j--)
        if (byte(x >> (j * 8)) != original[pos++])
          return ~Cost(0);
    }
    replay += primary * (pos - block * stride) + (r.pos + 7) / 8;
  }
  return replay;
}
