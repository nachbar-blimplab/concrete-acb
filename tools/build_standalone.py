"""Inline three.js r128 + OrbitControls into render/index.html -> one self-contained HTML file.
Usage: python3 tools/build_standalone.py THREE_PKG_DIR OUT.html   (THREE_PKG_DIR from `npm pack three@0.128.0`)"""
import sys, os
pkg, out = sys.argv[1], sys.argv[2]
s = open(os.path.join(os.path.dirname(__file__), '..', 'render', 'index.html')).read()
a = '<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>'
b = '<script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>'
assert a in s and b in s
t = open(os.path.join(pkg, 'build', 'three.min.js')).read().replace('</script', '<\\/script')
o = open(os.path.join(pkg, 'examples', 'js', 'controls', 'OrbitControls.js')).read()
open(out, 'w').write(s.replace(a, '<script>' + t + '</script>').replace(b, '<script>' + o + '</script>'))
