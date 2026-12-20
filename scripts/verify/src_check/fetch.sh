#!/bin/bash
cd "$(dirname "$0")"
for b in 199001 199507 199911 200305 200709 201011 201207 201503 201809 202107 202311 202507; do
  f=raw/banzuke_$b.html
  [ -s $f ] && [ $b != 202311 ] || { curl -s -A "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 Safari/605.1.15" -o $f -w "$b %{http_code} %{size_download}\n" "https://sumodb.sumogames.de/Banzuke.aspx?b=$b"; sleep 3; }
done
