// Static, finite straight-filament trace. Input and output are managed by
// magnetic_shield.py.
#include <algorithm>
#include <cmath>
#include <iostream>
#include <string>
#include <vector>

struct Vec {
  double x, y, z;
  Vec operator+(Vec b) const { return {x + b.x, y + b.y, z + b.z}; }
  Vec operator-(Vec b) const { return {x - b.x, y - b.y, z - b.z}; }
  Vec operator*(double s) const { return {x * s, y * s, z * s}; }
  double dot(Vec b) const { return x * b.x + y * b.y + z * b.z; }
  Vec cross(Vec b) const {
    return {y * b.z - z * b.y, z * b.x - x * b.z, x * b.y - y * b.x};
  }
};
std::istream &operator>>(std::istream &in, Vec &v) {
  return in >> v.x >> v.y >> v.z;
}

struct Wire {
  Vec a, axis;
  double length, scale;
};

// Same Biot-Savart segment integral as trace_r1.field, expressed in axial
// coordinates. The closest distance also bounds the next path step near a 70 mm
// winding.
Vec field(Vec p, const std::vector<Wire> &wires, double &gap) {
  Vec result{};
  double nearest = 1e9;
  for (const auto &w : wires) {
    Vec v = p - w.a;
    double s = v.dot(w.axis), t = s - w.length;
    Vec perp = v - w.axis * s;
    double rr = perp.dot(perp);
    double d = s < 0 ? s : (t > 0 ? t : 0);
    nearest = std::min(nearest, rr + d * d);
    if (w.scale == 0 || rr < 1e-22)
      continue;
    double factor =
        w.scale * (s / std::sqrt(rr + s * s) - t / std::sqrt(rr + t * t)) / rr;
    result = result + w.axis.cross(perp) * factor;
  }
  gap = std::sqrt(nearest) - .07;
  return result;
}

char trace(Vec p, Vec u, double k, double step,
           const std::vector<Wire> &wires, bool paths) {
  const Vec center{29.5, 0, 0};
  for (double path = 0; path < 120;) {
    if (paths)
      std::cout << path << " " << p.x << " " << p.y << " " << p.z << "\n";
    if (p.x >= 18.21 && p.x <= 40.79 && p.y * p.y + p.z * p.z <= 6.185 * 6.185)
      return 'H';
    Vec rel = p - center;
    if (path > 0 && rel.dot(rel) > 32 * 32)
      return 'E';
    double gap;
    Vec B = field(p, wires, gap);
    if (gap <= 1e-6)
      return 'W';
    double ds = std::min(
        {step, gap, .08 / (std::abs(k) * std::sqrt(B.dot(B)) + 1e-12)});
    // Midpoint magnetic rotation (Boris), preserving speed at fixed rigidity.
    double unused;
    Vec t = field(p + u * (ds * .5), wires, unused) * (k * ds * .5);
    Vec next = u + (u + u.cross(t)).cross(t) * (2 / (1 + t.dot(t)));
    p = p + (u + next) * (ds * .5);
    u = next;
    path += ds;
  }
  return 'U';
}

int main(int argc, char **argv) {
  int n;
  double step;
  if (!(std::cin >> n >> step) || step <= 0)
    return 1;
  std::vector<Wire> wires;
  for (int i = 0; i < n; ++i) {
    Vec a, b;
    double amps;
    if (!(std::cin >> a >> b >> amps))
      return 1;
    Vec delta = b - a;
    double length = std::sqrt(delta.dot(delta));
    if (length == 0)
      return 1;
    wires.push_back({a, delta * (1 / length), length, 1e-7 * amps});
  }
  if (argc == 2 && std::string(argv[1]) == "--field") {
    Vec p;
    double gap;
    std::cout.precision(16);
    while (std::cin >> p) {
      Vec b = field(p, wires, gap);
      std::cout << b.x << " " << b.y << " " << b.z << "\n";
    }
    return 0;
  }
  Vec p, u;
  double k;
  // Optional per-ray arc length and position samples, followed by the exit code.
  bool paths = argc == 2 && std::string(argv[1]) == "--paths";
  if (paths)
    std::cout.precision(10);
  while (std::cin >> p >> u >> k) {
    std::cout << trace(p, u, k, step, wires, paths);
    if (paths)
      std::cout << "\n";
  }
}
