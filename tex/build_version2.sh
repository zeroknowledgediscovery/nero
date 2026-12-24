#!/usr/bin/env bash
# Run from any directory. Requires ImageMagick, Perl, latexmk and pdfLaTeX.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p atlas_display
# Preserve the archived display fields against the manuscript's white page.
# Each CSV row is a top-to-bottom scanline of the deflated RGB stream.
# These are display data, never estimates of the original sector statistics.
for f in Figures/Atlas/{field_{0..4}_{0..2},scale_{0..2}}.png; do
  out="atlas_display/$(basename "$f" .png).csv"
  read -r width height <<<"$(identify -format '%w %h' "$f")"
  convert "$f" -background white -alpha remove -alpha off -depth 8 rgb:- |
  perl -MCompress::Zlib -e '
    my ($w,$h)=@ARGV;
    my ($z)=deflateInit(); print "row,deflated_rgb_hex\n";
    for my $i (0..$h-1) {
      read(STDIN,my $s,3*$w)==3*$w or die "short RGB row";
      my ($v)=$z->deflate($s); my ($t)=$z->flush($i==$h-1 ? Z_FINISH : Z_SYNC_FLUSH); print $i,",",uc(unpack("H*",$v.$t)),"\n";
    }
    die "extra data" if read(STDIN,my $x,1);
  ' "$width" "$height" > "$out.tmp"
  mv "$out.tmp" "$out"
done
latexmk -pdf -g -halt-on-error -interaction=nonstopmode version2.tex
