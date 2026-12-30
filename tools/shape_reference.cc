// Prints what HarfBuzz makes of each line of a file: `font|script|language|1 if right to left|features|text|before|after`,
// with characters in hexadecimal. For gen_text_fixtures.py.
//   g++ -O1 -I HARFBUZZ/src shape_reference.cc -o shape_reference -lpthread
#include "harfbuzz.cc"
#include "hb-ot.h"
#include <cstdio>
#include <string>
#include <vector>
#include <sstream>
#include <fstream>
#include <iostream>
using namespace std;
static vector<hb_codepoint_t> hx(const string&s){vector<hb_codepoint_t>v;stringstream t(s);string w;while(t>>w)v.push_back(stoul(w,0,16));return v;}
int main(int c,char**a){ifstream f(a[1]);string l,cur;hb_font_t*font=0;
 while(getline(f,l)){vector<string>p;string w;stringstream t(l);while(getline(t,w,'|'))p.push_back(w);p.resize(8);
  if(p[0]!=cur){cur=p[0];if(font)hb_font_destroy(font);auto b=hb_blob_create_from_file(cur.c_str());auto fc=hb_face_create(b,0);font=hb_font_create(fc);hb_ot_font_set_funcs(font);hb_face_destroy(fc);hb_blob_destroy(b);}
  auto B=hb_buffer_create();auto u=hx(p[5]),x=hx(p[6]),y=hx(p[7]);size_t n=u.size();
  vector<hb_codepoint_t>all=x;all.insert(all.end(),u.begin(),u.end());all.insert(all.end(),y.begin(),y.end());
  hb_buffer_add_codepoints(B,all.data(),all.size(),x.size(),n);
  hb_buffer_set_flags(B,(hb_buffer_flags_t)(HB_BUFFER_FLAG_BOT));
  hb_buffer_set_script(B,hb_script_from_string(p[1].c_str(),-1));hb_buffer_set_direction(B,p[3]=="1"?HB_DIRECTION_RTL:HB_DIRECTION_LTR);
  if(p[2]!=""){char s[40];string h=p[2];h.resize(4,' ');snprintf(s,40,"x-hbot-%02x%02x%02x%02x",h[0],h[1],h[2],h[3]);hb_buffer_set_language(B,hb_language_from_string(s,-1));}
  else hb_buffer_set_language(B,hb_language_from_string("und",-1));
  vector<hb_feature_t>ft;stringstream q(p[4]);while(getline(q,w,',')){hb_feature_t z;if(hb_feature_from_string(w.c_str(),-1,&z))ft.push_back(z);}
  const char*sh[]={"ot",0};
  hb_shape_full(font,B,ft.data(),ft.size(),sh);unsigned m;auto i=hb_buffer_get_glyph_infos(B,&m);auto o=hb_buffer_get_glyph_positions(B,&m);
  if(!hb_buffer_allocation_successful(B)) printf("FAIL"); else
  for(unsigned k=0;k<m;k++)printf(" %u=%d@%d,%d+%d",i[k].codepoint,(int)(i[k].cluster-x.size()),o[k].x_offset,o[k].y_offset,o[k].x_advance);
  printf("\n");fflush(stdout);hb_buffer_destroy(B);}
}
