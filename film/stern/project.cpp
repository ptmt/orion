// Static scene. Rasterise the actual ship at each camera pose and look up its
// radiance in the two neighbouring Cycles views. Coordinates in metres.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <thread>
#include <vector>

template <class F> void parallel_rows(int h, F draw) {
  auto pass = [&](int start) {
    for (int y = start; y < h; y += 3)
      draw(y);
  };
  std::thread a(pass, 1), b(pass, 2);
  pass(0);
  a.join();
  b.join();
}

using std::max;
using std::min;

struct Vec {
  float x, y, z;
  Vec operator+(Vec b) const { return {x + b.x, y + b.y, z + b.z}; }
  Vec operator-(Vec b) const { return {x - b.x, y - b.y, z - b.z}; }
  Vec operator*(float s) const { return {x * s, y * s, z * s}; }
  float dot(Vec b) const { return x * b.x + y * b.y + z * b.z; }
};

struct Camera {
  Vec right, up, back, eye;
  Vec project(Vec p, float f) const {
    float inv = -1 / back.dot(p);
    return {f * inv * right.dot(p), -f * inv * up.dot(p), inv};
  }
};

struct Plate {
  Vec rgb;
  float depth;
};

struct View {
  int w, h;
  float f;

  // Four coverage samples. Inverse depth is affine across each triangle.
  void depth(const Camera &c, const Vec *mesh, int count, float *z) const {
    auto vertex = [&](Vec v) {
      Vec p = c.project(v - c.eye, f * 2);
      return p + Vec{w - 0.5f, h - 0.5f, 0};
    };
    for (int i = 0; i < count; i += 3) {
      Vec a = vertex(mesh[i]), b = vertex(mesh[i + 1]), d = vertex(mesh[i + 2]);
      int l = max(0, int(ceilf(min({a.x, b.x, d.x}))));
      int r = min(2 * w - 1, int(max({a.x, b.x, d.x})));
      int top = max(0, int(ceilf(min({a.y, b.y, d.y}))));
      int bottom = min(2 * h - 1, int(max({a.y, b.y, d.y})));
      if (l > r || top > bottom)
        continue;
      b = b - a;
      d = d - a;
      float det = b.x * d.y - d.x * b.y;
      if (fabsf(det) < 1e-8f)
        continue;
      float k = 1 / det;
      for (int y = top; y <= bottom; ++y) {
        float *row = z + 2 * w * y;
        float dy = y - a.y;
        // Tighten the span for long, thin pipes and rail triangles.
        int start = l, end = r;
        if (r - l > 32) {
          float lo = r, hi = l;
          auto edge = [&](Vec p, Vec q) {
            if ((p.y <= y && q.y >= y) || (p.y >= y && q.y <= y)) {
              if (p.y == q.y) {
                lo = l;
                hi = r;
                return;
              }
              float x = p.x + (y - p.y) * (q.x - p.x) / (q.y - p.y);
              lo = min(lo, x);
              hi = max(hi, x);
            }
          };
          edge(a, a + b);
          edge(a, a + d);
          edge(a + b, a + d);
          start = max(l, int(lo) - 1);
          end = min(r, int(hi) + 1);
        }
        for (int x = start; x <= end; ++x) {
          float u = ((x - a.x) * d.y - dy * d.x) * k;
          float v = (dy * b.x - (x - a.x) * b.y) * k;
          if (u >= 0 && v >= 0 && u + v <= 1)
            row[x] = max(row[x], a.z + b.z * u + d.z * v);
        }
      }
    }
  }

  // Reject samples hidden by a closer surface in the source camera.
  void sample(const Plate *img, const Camera &c, Vec point, float blend,
              Vec &total, float &weight) const {
    Vec p = c.project(point - c.eye, f);
    float x = p.x + (w - 1) * 0.5f, y = p.y + (h - 1) * 0.5f;
    int i = int(x), j = int(y);
    if (i < 0 || j < 0 || i >= w - 1 || j >= h - 1)
      return;
    float dx = x - i, dy = y - j;
    for (int v = 0; v <= 1; v++)
      for (int u = 0; u <= 1; u++) {
        const Plate &q = img[(j + v) * w + i + u];
        float error = (q.depth * p.z - 1) * 650;
        float k =
            blend * (v ? dy : 1 - dy) * (u ? dx : 1 - dx) / (1 + error * error);
        weight += k;
        total = total + q.rgb * k;
      }
  }

  void sky(const Camera &c, const Camera &next, const Vec *stars, int n,
           Vec *img) const {
    for (int i = 0; i < n; ++i) {
      Vec ray = stars[i * 2], flux = stars[i * 2 + 1];
      Vec p = c.project(ray, f);
      if (p.z <= 0 || fabsf(p.x) > w / 2 + 14 || fabsf(p.y) > h / 2 + 14)
        continue;
      Vec motion = (next.project(ray, f) - p) * 0.45f;
      float level = max({flux.x, flux.y, flux.z});
      // Detector PSF and a wider halo on brighter stars. Integrate along
      // the shutter sweep to avoid strobing during the camera turn.
      float sigma = 1.35f + 0.78f * min(1.f, sqrtf(level));
      float norm = 1 / (2 * sigma * sigma);
      float gain = 35.f * norm / 3.14159265f;
      float span = sqrtf(motion.dot(motion));
      int steps = max(1, int(ceilf(span / 2)));
      for (int j = 0; j < steps; ++j) {
        Vec center = p + motion * ((j + .5f) / steps - .5f);
        float cx = center.x + (w - 1) * .5f, cy = center.y + (h - 1) * .5f;
        int radius = int(3.5f * sigma + 1);
        for (int y = max(0, int(cy) - radius);
             y <= min(h - 1, int(cy) + radius); ++y)
          for (int x = max(0, int(cx) - radius);
               x <= min(w - 1, int(cx) + radius); ++x) {
            float rr = (x - cx) * (x - cx) + (y - cy) * (y - cy);
            int idx = y * w + x;
            img[idx] = img[idx] + flux * (gain / steps * expf(-rr * norm));
          }
      }
    }
  }
};

// poses: current, next shutter, preceding key, following key.
extern "C" void draw(int w, int h, float f, const Camera *poses,
                     const Vec *mesh, int count, const Plate *first,
                     const Plate *last, float t, const Vec *stars, int n,
                     Vec *img) {
  View view{w, h, f};
  auto &c = poses[0];
  view.sky(c, poses[1], stars, n, img);
  std::vector<float> z(4 * w * h);
  view.depth(c, mesh, count, z.data());
  parallel_rows(h, [&](int y) {
    for (int x = 0; x < w; ++x) {
      const float *ptr = z.data() + 4 * w * y + 2 * x;
      float zs[] = {ptr[0], ptr[1], ptr[2 * w], ptr[2 * w + 1]};
      float near = max({zs[0], zs[1], zs[2], zs[3]});
      if (near == 0)
        continue;
      Vec rgb{};
      for (int s = 0; s < 4; ++s) {
        if (zs[s] == 0) {
          rgb = rgb + img[y * w + x];
          continue;
        }
        float u = (x - w * .5f + .25f + .5f * (s % 2)) / f;
        float v = (y - h * .5f + .25f + .5f * (s / 2)) / f;
        Vec point = c.eye + (c.right * u - c.up * v - c.back) * (1 / zs[s]);
        Vec colour{};
        float weight = 0;
        view.sample(first, poses[2], point, 1 - t, colour, weight);
        view.sample(last, poses[3], point, t, colour, weight);
        rgb = rgb + colour * (39 / max(1e-12f, weight));
      }
      img[y * w + x] = rgb * .25f;
    }
  });
}

// Scatter light in two bands. A box prefilter keeps the energy of small stars.
static void scatter(int w, int h, const Vec *source, Vec *dest, int scale,
                    float gain) {
  int width = w / scale, height = h / scale;
  std::vector<Vec> small(width * height), tmp(width * height);
  for (int y = 0; y < height; ++y)
    for (int x = 0; x < width; ++x) {
      Vec sum{};
      for (int j = 0; j < scale; ++j)
        for (int i = 0; i < scale; ++i)
          sum = sum + source[(y * scale + j) * w + x * scale + i];
      small[y * width + x] = sum * (gain / (scale * scale));
    }
  for (int stride : {1, width}) {
    for (int i = 0; i < width * height; ++i) {
      Vec a{};
      int pos = stride == 1 ? i % width : i / width;
      float norm = 0;
      for (int j = max(-10, -pos);
           j <= min(10, (stride == 1 ? width : height) - pos - 1); ++j) {
        float k = expf(-j * j * .05f);
        a = a + small[i + j * stride] * k;
        norm += k;
      }
      tmp[i] = a * (1 / norm);
    }
    small.swap(tmp);
  }
  parallel_rows(h, [&](int y) {
    float v = max(0.f, (y + .5f) / scale - .5f);
    int j = min(int(v), height - 2);
    v = min(1.f, v - j);
    for (int x = 0; x < w; ++x) {
      float u = max(0.f, (x + .5f) / scale - .5f);
      int i = min(int(u), width - 2);
      u = min(1.f, u - i);
      const Vec *p = small.data() + width * j + i;
      dest[y * w + x] = dest[y * w + x] +
                        (p[0] * (1 - u) + p[1] * u) * (1 - v) +
                        (p[width] * (1 - u) + p[width + 1] * u) * v;
    }
  });
}

extern "C" void finish(int w, int h, const Vec *source, uint32_t seed,
                       uint8_t *result) {
  std::vector<Vec> bloom(w * h);
  scatter(w, h, source, bloom.data(), 8, .22f);
  scatter(w, h, source, bloom.data(), 32, .13f);
  float curve[32768];
  for (int i = 0; i < 32768; ++i) {
    float a = i / 8192.f;
    curve[i] =
        255 * powf((a * (2.51f * a + .03f)) / (a * (2.43f * a + .59f) + .14f),
                   1 / 2.2f);
  }
  for (int y = 0; y < h; ++y)
    for (int x = 0; x < w; ++x) {
      int i = y * w + x;
      float u = 2.f * x / w - 1, v = 2.f * y / h - 1;
      Vec a = (source[i] + bloom[i]) * (1 - .24f * u * u - .11f * v * v) +
              Vec{.0015f, .0026f, .005f};
      seed = 1664525u * seed + 1013904223u;
      float dither = (int(seed >> 24) - 127) * .007f + .5f;
      auto map = [&](float v) {
        return uint8_t(min(
            255.f, curve[std::clamp(int(8192 * v + .5f), 0, 32767)] + dither));
      };
      result[3 * i] = map(a.x);
      result[3 * i + 1] = map(a.y);
      result[3 * i + 2] = map(a.z);
    }
}

// Reproject the glass and switches using the same mesh depth pass as the hull.
// Each screen uses its own pair of orthogonal axes in world space.
struct Screen {
  Vec origin, right, down;
};

struct RGB {
  uint8_t r, g, b;
  operator Vec() const { return {float(r), float(g), float(b)}; }
};

static Vec bilinear(const RGB *image, int w, int h, float x, float y) {
  x = std::clamp(x, 0.f, float(w - 1));
  y = std::clamp(y, 0.f, float(h - 1));
  int i = min(int(x), w - 2), j = min(int(y), h - 2);
  float u = x - i, v = y - j;
  const RGB *p = image + j * w + i;
  return (Vec(p[0]) * (1 - u) + Vec(p[1]) * u) * (1 - v) +
         (Vec(p[w]) * (1 - u) + Vec(p[w + 1]) * u) * v;
}

extern "C" void bridge(int w, int h, float f, const Camera *poses,
                       const Vec *mesh, int count, const Screen *screens,
                       const RGB *plate, int pw, int ph, const RGB *feeds,
                       int fw, int fh, RGB *out) {
  const Camera &base = poses[0], &cam = poses[1];
  std::vector<float> z(4 * w * h);
  View{w, h, f}.depth(cam, mesh, count, z.data());
  parallel_rows(h, [&](int y) {
    for (int x = 0; x < w; ++x) {
      Vec total{};
      for (int s = 0; s < 4; ++s) {
        int i = 2 * x + s % 2, j = 2 * y + s / 2;
        float iz = z[j * 2 * w + i];
        if (iz == 0)
          continue;
        float a = (i + .5f - w) / (2 * f), b = (j + .5f - h) / (2 * f);
        Vec p = cam.eye + (cam.right * a - cam.up * b - cam.back) * (1 / iz);
        int n = p.x < screens[1].origin.x   ? 0
                : p.x < screens[2].origin.x ? 1
                                            : 2;
        const Screen &panel = screens[n];
        Vec local = p - panel.origin;
        float u = local.dot(panel.right), v = local.dot(panel.down);
        Vec light{};
        if (u >= 0 && u <= 1 && v >= 0 && v <= 1) {
          light = bilinear(feeds + n * fw * fh, fw, fh, u * fw - .5f,
                           v * fh - .5f) *
                  (n == 1 ? 1.f : .78f);
          // A reflected cabin strip 0.5 m behind the glass follows about
          // 30% of the eye displacement. Fade the offset at the bezel.
          float edge = min({u, v, 1 - u, 1 - v});
          p = p - (cam.eye - base.eye) * (.3f * min(1.f, edge * 70));
        }
        Vec q = base.project(p - base.eye, f);
        Vec glass =
            bilinear(plate, pw, ph, q.x + (pw - 1) * .5f, q.y + (ph - 1) * .5f);
        auto screen = [](float g, float l) { return g + l * (1 - g / 255.f); };
        total = total + Vec{screen(glass.x, light.x), screen(glass.y, light.y),
                            screen(glass.z, light.z)};
      }
      out[y * w + x] = {uint8_t(total.x * .25f + .5f),
                        uint8_t(total.y * .25f + .5f),
                        uint8_t(total.z * .25f + .5f)};
    }
  });
}
