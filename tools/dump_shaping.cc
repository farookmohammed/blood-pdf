// Prints the character data that text shaping needs, from HarfBuzz's own tables, for
// gen_shaping.py. Build it against a HarfBuzz checkout:
//   g++ -O1 -std=c++17 -I HARFBUZZ/src -o dump_shaping dump_shaping.cc
#include "harfbuzz.cc"
#include <cstdio>

int main() {
  auto *u = hb_unicode_funcs_get_default();
  for (unsigned c = 0; c < 0x110000; c++) {
    unsigned gc = u->general_category(c), ind = hb_indic_get_categories(c);
    char s[5] = {0};
    hb_tag_to_string(hb_unicode_script(u, c), s);
    printf("P %X %u %u %s %u %u %u %u %u %u\n", c, gc, HB_UNICODE_GENERAL_CATEGORY_IS_MARK(gc) ? u->modified_combining_class(c) : 0, s,
      get_joining_type(c, (hb_unicode_general_category_t) gc), ind & 0xFF, ind >> 8, hb_use_get_category(c),
      (unsigned) u->is_default_ignorable(c), (unsigned) _hb_unicode_is_emoji_Extended_Pictographic(c));
    hb_codepoint_t a, b, ab;
    if (c - 0xAC00u >= 11172 && u->decompose(c, &a, &b)) printf("D %X %X %X %d\n", c, a, b, b && u->compose(a, b, &ab) && ab == c);
  }
  for (unsigned i = 0; i <= SHAPING_TABLE_LAST - SHAPING_TABLE_FIRST; i++) {
    auto *r = shaping_table[i];
    if (r[0] | r[1] | r[2] | r[3]) printf("A %X %X %X %X %X\n", SHAPING_TABLE_FIRST + i, r[0], r[1], r[2], r[3]);
  }
  for (auto &f : ligature_3_table) for (auto &l : f.ligatures) if (l.ligature) printf("L 3 %X %X %X %X\n", l.ligature, f.first, l.components[0], l.components[1]);
  for (auto &f : ligature_table) for (auto &l : f.ligatures) if (l.ligature) printf("L 2 %X %X %X\n", l.ligature, f.first, l.components[0]);
  for (auto &f : ligature_mark_table) for (auto &l : f.ligatures) if (l.ligature) printf("L 1 %X %X %X\n", l.ligature, f.first, l.components[0]);
}
