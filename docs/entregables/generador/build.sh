#!/bin/bash
# build.sh <carpeta> <salida.docx>: empaqueta una carpeta de Office Open XML como .docx
set -e
cd "$1" && rm -f "$2" && zip -qXr "$2" . -x '.*' && zip -qd "$2" '*/' 2>/dev/null || true
