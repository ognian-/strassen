// Optional GMP acceleration for the four-parameter Pascal sign test.
#include <cassert>
#include <gmp.h>
#include <iostream>
using namespace std;
constexpr int N = 24;
using LL = long long;
LL rows[N][N][15];
mpz_t A[N][N], num;
void determinant(int x, int y, int z, int w) {
  LL mon[] = {1,
              x,
              y,
              z,
              w,
              x * (x - 1) / 2,
              x * y,
              x * z,
              x * w,
              y * (y - 1) / 2,
              y * z,
              y * w,
              z * (z - 1) / 2,
              z * w,
              w * (w - 1) / 2};
  for (int i = 0; i < N; i++)
    for (int j = 0; j < N; j++) {
      LL v = 0;
      for (int k = 0; k < 15; k++)
        v += mon[k] * rows[i][j][k];
      assert(0 <= v && v < 1000000);
      mpz_set_si(A[i][j], v);
    }
  int sign = 1;
  for (int k = 0; k < N - 1; k++) {
    if (!mpz_sgn(A[k][k])) {
      int j = k + 1;
      while (j < N && !mpz_sgn(A[j][k]))
        j++;
      if (j == N) {
        cout << "0\n";
        return;
      }
      for (int l = k; l < N; l++)
        mpz_swap(A[j][l], A[k][l]);
      sign = -sign;
    }
    for (int i = k + 1; i < N; i++) {
      bool below = mpz_sgn(A[i][k]);
      for (int j = k + 1; j < N; j++) {
        bool product = below && mpz_sgn(A[k][j]);
        if (!product && !mpz_sgn(A[i][j]))
          continue;
        mpz_mul(num, A[k][k], A[i][j]);
        if (product)
          mpz_submul(num, A[i][k], A[k][j]);
        if (k)
          mpz_divexact(A[i][j], num, A[k - 1][k - 1]);
        else
          mpz_swap(num, A[i][j]);
      }
    }
  }
  if (sign < 0)
    mpz_neg(A[N - 1][N - 1], A[N - 1][N - 1]);
  mpz_out_str(stdout, 10, A[N - 1][N - 1]);
  cout << '\n';
}
int main() {
  int cap;
  cin >> cap;
  assert(0 <= cap && cap <= 48);
  for (auto &a : rows)
    for (auto &b : a)
      for (auto &c : b) {
        cin >> c;
        assert(-100000 <= c && c <= 100000);
      }
  mpz_init(num);
  for (auto &a : A)
    for (auto &b : a)
      mpz_init(b);
  for (int i = 0; i <= cap; i++)
    for (int j = 0; j <= cap - i; j++)
      for (int k = 0; k <= cap - i - j; k++)
        for (int l = 0; l <= cap - i - j - k; l++)
          determinant(i, j, k, l);
  mpz_clear(num);
  for (auto &a : A)
    for (auto &b : a)
      mpz_clear(b);
}
