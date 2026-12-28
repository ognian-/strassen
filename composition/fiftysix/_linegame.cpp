// Simultaneous rival minimax. Byte vectors are small unsigned integers.
// No rounding in either the recurrence or the test for an exact recurrence.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <immintrin.h>
#include <vector>

namespace {
constexpr int N = 16, J = 10;
using Mapping = std::array<std::array<std::uint8_t, J>, N>;
Mapping next_state;
struct Vector {
  __m128i x;
  explicit Vector(int v = 0) : x(_mm_set1_epi8(v)) {}
  explicit Vector(__m128i z) : x(z) {}
  bool operator<=(Vector v) const {
    return _mm_testz_si128(_mm_subs_epu8(x, v.x), _mm_set1_epi8(-1));
  }
  Vector join(Vector v) const { return Vector(_mm_max_epu8(x, v.x)); }
  Vector shift(int p) const { return Vector(_mm_add_epi8(x, Vector(p).x)); }
  bool operator<(const Vector &v) const { return std::memcmp(&x,&v.x,16)<0; }
  bool operator==(const Vector &v) const { return std::memcmp(&x,&v.x,16)==0; }
  unsigned char &at(int i) { return reinterpret_cast<unsigned char *>(&x)[i]; }
};
using Rows = std::vector<Vector>;
using Bank = std::array<Rows, N>;

void insert(Rows &v, Vector y) {
  for (auto z:v) if (z<=y) return;
  auto it=std::remove_if(v.begin(),v.end(),[&](Vector z){return y<=z;});
  v.erase(it,v.end());
  v.push_back(y);
}
Rows intersect(const Rows &u,const Rows &v) {
  Rows result;
  result.reserve(u.size());
  // If u_i is already covered it is irredundant in the new intersection.
  for (auto a:u) if (std::any_of(v.begin(),v.end(),[&](Vector b){return b<=a;}))
    result.push_back(a);
  for (auto a:u) {
    if (std::any_of(v.begin(),v.end(),[&](Vector b){return b<=a;})) continue;
    for (auto b:v) insert(result,a.join(b));
  }
  return result;
}
int advance(Bank &bank, const std::vector<Mapping> &prices) {
  // At entry the global minimum is zero. Anchor all interim values at 16.
  Bank output;
  for (auto &row:output) row.emplace_back(0);
  for (const Mapping &c:prices) {
    Bank masked;
    for (int a=0;a<N;a++) for (auto z:bank[a]) {
      Vector w;
      for (int b=0;b<N;b++) {
        int f=0;
        for (int k=0;k<J;k++)
          f=std::max(f,16+z.at(next_state[b][k])-c[b][k]);
        w.at(b)=f;
      }
      masked[a].push_back(w);
    }
    for (int a=0;a<N;a++) {
      Rows corner;
      for (int j=0;j<J;j++)
        for (auto v:masked[next_state[a][j]])
          insert(corner,v.shift(c[a][j]));
      output[a]=intersect(output[a],corner);
    }
  }
  int low=255,high=0;
  for (auto &set:output) {
    assert(!set.empty());
    for (auto v:set) for (int b=0;b<N;b++) {
      low=std::min<int>(low,v.at(b));
      high=std::max<int>(high,v.at(b));
    }
  }
  assert(high-low<=12 && low>=10);
  for(auto &set:output) {
    for(auto &v:set)v=v.shift(-low);
    std::sort(set.begin(),set.end());
  }
  bank=std::move(output);
  return low-16;
}
int read(int m) {
  int z;
  assert(std::scanf("%d",&z)==1 && z>=0 && z<m);
  return z;
}
} // namespace

int main() {
  for(auto &row:next_state) for(auto &k:row) k=read(N);
  std::vector<Mapping> prices(read(257));
  for (auto &table:prices) for(auto &row:table) for(auto &k:row) k=read(16);
  Bank bank;
  for(auto &row:bank)row.emplace_back(0);
  std::vector<Bank> seen;
  int off=0;
  for(int n=0;;n++) {
    int value=255,total=0;
    for(auto r:bank[0])value=std::min<int>(r.at(0),value);
    for(const auto &row:bank)total+=row.size();
    auto found=std::find(seen.begin(),seen.end(),bank);
    int prior=found==seen.end()?-1:int(found-seen.begin());
    std::printf("%d %d %d %d %d\n",n,off,off+value,total,prior);
    std::fflush(stdout);
    if(prior>=0)break;
    seen.push_back(bank);
    off+=advance(bank,prices);
  }
}
