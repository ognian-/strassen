#pragma once
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;

template <int C> struct Bits {
  uint64_t a[C]{};
  bool any() const {
    uint64_t t = 0;
    for (auto u : a)
      t |= u;
    return t;
  }
  void set(int j) { a[j >> 6] |= uint64_t(1) << (j & 63); }
  int first() const {
    for (int j = 0; j < C; j++)
      if (a[j])
        return 64 * j + countr_zero(a[j]);
    return -1;
  }
  int size() const {
    int s = 0;
    for (auto t : a)
      s += popcount(t);
    return s;
  }
  bool operator==(const Bits &) const = default;
  Bits operator&(Bits v) const {
    for (int j = 0; j < C; j++)
      v.a[j] &= a[j];
    return v;
  }
  Bits operator-(Bits v) const {
    for (int j = 0; j < C; j++)
      v.a[j] = a[j] & ~v.a[j];
    return v;
  }
  Bits operator|(Bits v) const {
    for (int j = 0; j < C; j++)
      v.a[j] |= a[j];
    return v;
  }
};
