// Rotate around the observer's line of sight. Only the trailing plume can
// extend beyond the source image. Continue its edge profile into the sky.
#include <algorithm>
#include <cmath>
#include <cstdint>
using namespace std;
constexpr int W = 1920, H = 1080;
extern "C" void project(const uint8_t *src, uint8_t *dst, float ox, float oy,
                        float cx, float cy, float angle, float scale) {
  const float c = cos(angle) / scale, s = sin(angle) / scale;
  for (int j = 0; j < H; j++) {
    for (int i = 0; i < W; i++, dst += 3) {
      float x = (i - cx) * c - (j - cy) * s;
      float y = (i - cx) * s + (j - cy) * c;
      float radius =
          max(x / (x < 0 ? -ox : W - 1 - ox), y / (y < 0 ? -oy : H - 1 - oy));
      float gain = 1;
      if (radius > 1) {
        x /= radius;
        y /= radius;
        gain = expf(-.94f * (radius - 1));
      }
      x = clamp(x + ox, 0.f, W - 1.001f);
      y = clamp(y + oy, 0.f, H - 1.001f);
      int l = int(x), t = int(y);
      const uint8_t *a = src + 3 * (t * W + l);
      const uint8_t *b = a + W * 3;
      float u = x - l, v = y - t;
      for (int k = 0; k < 3; k++) {
        float top = a[k] + u * (a[k + 3] - a[k]);
        float bottom = b[k] + u * (b[k + 3] - b[k]);
        dst[k] = uint8_t(.5f + gain * (top + v * (bottom - top)));
      }
    }
  }
}
