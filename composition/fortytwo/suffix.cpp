#include <cstddef>
extern "C" void reverse_items(void *const *src, void **dst, std::size_t n) {
  for (std::size_t j = 0; j < n; ++j)
    dst[j] = src[n - j - 1];
}
