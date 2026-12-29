// Remove old addresses only when the surviving relation space still covers all.
#include <cassert>
#include <cstdint>
#include <iostream>
using W = uint64_t;
struct T {
  W a{}, b{};
  W any() const { return a | b; }
  T neg() const { return {b, a}; }
  T plus(T t) const {
    W x = ~any(), y = ~t.any();
    return {(x & t.a) | (a & y) | (b & t.b), (x & t.b) | (b & y) | (a & t.a)};
  }
};
static T cols[14];
static W binary[14];
static int cost, budget;
T unit(W h) { return {h, 0}; }
T norm(T x, W h) { return x.a & h ? x : x.neg(); }
T subtract(T x, T y, W h) {
  return x.a & h ? x.plus(y.neg()) : (x.b & h ? x.plus(y) : x);
}
W low(W v) { return v & -v; }
struct K {
  W B[9]{};
  T C[9]{};
  int dim{};
  bool build(W addr) {
    W bid[39]{}, odd = addr, even = addr;
    T cid[39]{};
    int r, s;
    for (int i = 0; i < 14; i++) {
      W v = binary[i] & addr;
      while (v) {
        r = __builtin_ctzll(v);
        if (!bid[r]) {
          bid[r] = v;
          even ^= low(v);
          break;
        }
        v ^= bid[r];
      }
      if (!v)
        return false;
      T x{cols[i].a & addr, cols[i].b & addr};
      while (x.any()) {
        W h = low(x.any());
        s = __builtin_ctzll(h);
        if (!cid[s].a) {
          cid[s] = norm(x, h);
          odd ^= h;
          break;
        }
        x = subtract(x, cid[s], h);
      }
      if (!x.any())
        return false;
    }
    W u = 0, v = 0;
    for (; even; even &= even - 1, odd &= odd - 1) {
      W z = low(even);
      T l = unit(low(odd));
      for (int j = 38; j >= 0; j--) {
        W h = W(1) << j;
        if (__builtin_parityll(z & bid[j]))
          z |= h;
        T k = cid[j];
        if (k.a) {
          int q = __builtin_popcountll((l.a & k.a) | (l.b & k.b)) -
                  __builtin_popcountll((l.a & k.b) | (l.b & k.a));
          if ((q + 39) % 3 == 1)
            l.b |= h;
          if ((q + 39) % 3 == 2)
            l.a |= h;
        }
      }
      B[dim] = z;
      C[dim++] = l;
      u |= z;
      v |= l.any();
    }
    return u == addr && v == addr;
  }

  bool erase(const K &k, W addr, W h) {
    W w = 0, u = 0, v = 0;
    for (int i = 0; i < k.dim; i++) {
      W x = k.B[i];
      if (x & h) {
        if (!w) {
          w = x;
          continue;
        }
        x ^= w;
      }
      u |= x;
      B[dim++] = x;
    }
    if (u != addr)
      return false;
    int d = 0;
    T z{};
    for (int i = 0; i < k.dim; i++) {
      T x = k.C[i];
      if (x.any() & h) {
        if (!z.a) {
          z = norm(x, h);
          continue;
        }
        x = subtract(x, z, h);
      }
      v |= x.any();
      C[d++] = x;
    }
    assert(d == dim && w && z.a);
    return v == addr;
  }
};

W calls[10], cnt[10];
bool emit;
void visit(const K &k, W addr, W avail) {
  cnt[k.dim]++;
  if (k.dim == cost) {
    if (emit)
      std::cout << "menu " << addr << '\n';
    return;
  }
  while (__builtin_popcountll(avail) >= k.dim - cost) {
    W h = low(avail);
    avail ^= h;
    K l;
    calls[k.dim - 1]++;
    if (l.erase(k, addr ^ h, h))
      visit(l, addr ^ h, avail);
  }
}
void select_rows(int k, int j, W addr) {
  if (k) {
    for (int i = j; i <= 39 - k; i++)
      select_rows(k - 1, i + 1, addr | (W(1) << i));
  } else {
    K x;
    calls[budget]++;
    if (x.build(addr)) {
      assert(x.dim == budget);
      visit(x, addr, 16383);
    }
  }
}

int main() {
  for (int i = 0; i < 39; i++)
    for (int j = 0; j < 14; j++) {
      int z;
      std::cin >> z;
      W h = W(1) << i;
      if (z % 2)
        binary[j] |= h;
      if (z % 3 == 1)
        cols[j].a |= h;
      if (z % 3 == 2)
        cols[j].b |= h;
    }
  while (std::cin >> budget >> cost >> emit) {
    assert(budget >= cost && cost > 0 && budget <= 9);
    for (int i = 0; i < 10; i++)
      calls[i] = cnt[i] = 0;
    select_rows(budget, 14, 16383);
    std::cout << "round " << budget << ' ' << cost;
    for (int i = budget; i >= cost; i--)
      std::cout << ' ' << calls[i] << ' ' << cnt[i];
    std::cout << std::endl;
  }
}
