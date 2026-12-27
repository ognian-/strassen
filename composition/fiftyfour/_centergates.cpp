// Multiplication count for a Boolean table on the five centre digits.
// Quotient by affine output, then close each tier under affine input changes.
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using mask = uint32_t;
using Signals = array<mask, 4>;
constexpr mask digits[5] = {0xaaaaaaaa, 0xcccccccc, 0xf0f0f0f0, 0xff00ff00,
                            0xffff0000};
mask affine[64], rotate_byte[4][256];

// The values at 0 and the five coordinate vectors uniquely fix the affine
// part. Discard those six positions to obtain a dense index in 26 bits.
mask normalize(mask f) {
  mask idx = (f & 7) | ((f >> 1) & 8) | ((f >> 4) & 16) | ((f >> 11) & 32);
  return f ^ affine[idx];
}
mask pack(mask f) {
  return ((f >> 3) & 1) | ((f >> 4) & 14) | ((f >> 5) & 0x7f0) |
         ((f >> 6) & 0x3fff800);
}
void init() {
  for (int j = 0; j < 32; ++j)
    rotate_byte[j >> 3][1 << (j & 7)] = 1u << ((2 * j % 32) + (j >> 4));
  for (auto &row : rotate_byte)
    for (int i = 1; i < 256; ++i)
      row[i] = row[i & -i] | row[i & (i - 1)];
  for (int j = 0; j < 64; ++j) {
    mask f = j & 1 ? ~mask(0) : 0;
    for (int i = 0; i < 5; ++i)
      if (((j >> (i + 1)) ^ j) & 1)
        f ^= digits[i];
    affine[j] = f;
    assert(normalize(f) == 0);
  }
}

array<uint8_t, 1 << 26> tier{};
vector<mask> pending;
unsigned reached = 0;
void offer(mask f, unsigned depth) {
  mask u = normalize(f), h = pack(u);
  if (!tier[h]) {
    tier[h] = depth + 1;
    pending.push_back(u);
    ++reached;
  }
}
void closure(unsigned depth) {
  constexpr mask a = digits[0], b = digits[1];
  while (!pending.empty()) {
    mask f = pending.back();
    pending.pop_back();
    // Flip bit 0, add bit 1 into 0, swap 0 and 1, rotate all five.
    offer(((f & a) >> 1) | ((f & ~a) << 1), depth);
    offer((f & ~b) | ((f & b & a) >> 1) | ((f & b & ~a) << 1), depth);
    offer((f & ~(a ^ b)) | ((f & a & ~b) << 1) | ((f & ~a & b) >> 1), depth);
    offer(rotate_byte[0][f & 255] | rotate_byte[1][(f >> 8) & 255] |
              rotate_byte[2][(f >> 16) & 255] | rotate_byte[3][f >> 24],
          depth);
  }
}

mask parity(int index, int rank, int d, const Signals &terms) {
  assert(index >= 0 && index < 1 << (rank + d));
  mask t = 0;
  for (int j = 0; j < rank + d; ++j)
    if (index >> j & 1)
      t ^= j < rank ? digits[j] : terms[j - rank];
  return t;
}

template <class F> void operands(int rank, int d, const Signals &terms, F use) {
  // A dependent raw linear form uses the current basis. An independent one
  // extends it. In either case all prior product coefficients remain free.
  for (int i = 1; i < (1 << (rank + d)); ++i)
    use(rank, parity(i, rank, d, terms));
  if (rank < 5)
    for (int z = 0; z < (1 << d); ++z)
      use(rank + 1, digits[rank] ^ parity(z, 0, d, terms));
}
void programs(int rank, int d, Signals &terms, int limit) {
  if (d == limit) {
    for (int i = 0; i < 1 << d; ++i)
      offer(parity(i, 0, d, terms), limit);
    return;
  }
  operands(rank, d, terms, [&](int a, mask u) {
    operands(a, d, terms, [&](int b, mask v) {
      terms[d] = u & v;
      programs(b, d + 1, terms, limit);
    });
  });
}

// Sufficient witnesses at four products. Each adjacent pair describes
// two linear inputs. The last mask selects the linear output.
constexpr int four[][9] = {
    {25, 21, 29, 51, 10, 58, 81, 144, 429},
    {5, 7, 1, 22, 81, 14, 121, 238, 343},
    {19, 17, 34, 22, 62, 104, 93, 143, 484},
    {3, 8, 61, 37, 12, 82, 137, 19, 453},
    {8, 12, 2, 15, 103, 23, 50, 176, 495},
    {10, 27, 3, 31, 50, 120, 219, 79, 319},
    {9, 14, 13, 37, 118, 46, 60, 54, 454},
    {15, 29, 22, 3, 39, 117, 161, 189, 335},
    {24, 28, 13, 19, 62, 108, 230, 31, 470},
    {3, 4, 37, 53, 105, 69, 219, 191, 261},
    {28, 7, 48, 53, 96, 67, 245, 107, 313},
    {3, 7, 19, 14, 48, 31, 116, 9, 420},
    {3, 5, 53, 23, 47, 69, 197, 60, 468},
    {7, 24, 8, 48, 103, 66, 73, 185, 464},
    {6, 13, 24, 31, 14, 35, 197, 165, 390},
    {3, 18, 5, 39, 63, 115, 206, 14, 446},
    {13, 28, 46, 14, 56, 118, 189, 135, 401},
    {20, 19, 50, 31, 60, 49, 67, 192, 501},
    {26, 8, 54, 29, 12, 121, 87, 133, 396},
    {29, 26, 26, 3, 34, 53, 17, 104, 386},
    {5, 29, 6, 32, 107, 64, 152, 140, 429},
    {16, 2, 30, 53, 64, 31, 128, 218, 279},
    {26, 22, 15, 27, 85, 127, 70, 171, 406},
    {2, 10, 12, 37, 39, 71, 53, 217, 367},
    {27, 8, 26, 29, 21, 106, 195, 99, 267},
    {30, 14, 25, 63, 42, 44, 165, 116, 388},
};

int main() {
  init();
  Signals terms{};
  for (int d = 0; d <= 3; ++d) {
    programs(0, 0, terms, d);
    closure(d);
    cout << reached << " ";
  }
  for (auto &program : four) {
    for (int j = 0; j < 4; ++j)
      terms[j] = parity(program[2 * j], 5, j, terms) &
                 parity(program[2 * j + 1], 5, j, terms);
    offer(parity(program[8], 5, 4, terms), 4);
    closure(4);
  }
  assert(reached == tier.size());
  cout << reached << "\n";
  mask f;
  while (cin >> f)
    cout << int(tier[pack(normalize(f))]) - 1 << "\n";
}
