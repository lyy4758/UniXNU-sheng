#!/usr/bin/env python3
"""Refuse to look for root on Android userdata; target only unixnu."""
from pathlib import Path
import subprocess
root=Path(__file__).resolve().parents[1]/"drivers"/"ShengUfs"
assert subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],text=True).strip()=="d9cdb02ce0f9a601224612cbbc791dc71c101801"
header=root/"RootLayout.h"
text=header.read_text()
old='static const char wanted[] = "userdata";'
new='static const char wanted[] = "unixnu";'
assert text.count(old)==1 and new not in text
header.write_text(text.replace(old,new))
test=root/"tests"/"RootLayout.cpp"
text=test.read_text()
old='for(unsigned i=0;i<8;++i)entries[56+2*i]="userdata"[i];'
new='for(unsigned i=0;i<6;++i)entries[56+2*i]="unixnu"[i];'
assert text.count(old)==1
text=text.replace(old,new)
anchor='  expect([]{},true,0);'
added=anchor+"""
  // Missing unixnu is a failure: Android userdata must never be treated as root.
  expect([]{memset(entries+56,0,72);for(unsigned i=0;i<8;++i)entries[56+2*i]="userdata"[i];},false,0);
  // With both partitions present, the only root read is from unixnu.
  {
    fixture();userdata=128;put64(entries+32,128);
    uint8_t *android=entries+128;android[0]=2;android[16]=3;
    put64(android+32,8);put64(android+40,127);
    for(unsigned i=0;i<8;++i)android[56+2*i]="userdata"[i];
    checksums();RootLayout layout;const char *why=nullptr;
    assert(findRootLayout(&layout,&why) && layout.manifestStatus==0 && layout.userdataFirst==128);
  }
"""
assert text.count(anchor)==1
test.write_text(text.replace(anchor,added))
print("Root layout targets unixnu only; two dual-boot isolation host checks added.")
