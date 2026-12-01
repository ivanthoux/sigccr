#!/bin/bash
# Genera un entregable en Word y PDF a partir del documento base y de los generadores (K07).
#   bash docs/entregables/generar.sh tf       Trabajo Final
#   bash docs/entregables/generar.sh dic      Diccionario de datos
#   bash docs/entregables/generar.sh manual   Manual de usuario (capturas en docs/entregables/manual/img)
# Requiere python3 con lxml y Pillow, LibreOffice (soffice) y poppler-utils (pdfinfo, pdftotext). El documento
# base es TRABAJO_FINAL_v19.docx descomprimido en docs/entregables/base/ (no se versiona: ver README.md).
# Repite la generación hasta que los números de página de los índices coinciden con los del PDF (como máximo 5 pases).
set -uo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"
G="$AQUI/generador"; BASE="${BASE:-$AQUI/base}"; SALIDA="${SALIDA:-$AQUI/salida}"
TIPO="${1:?Uso: generar.sh tf|dic|manual}"
[[ -f "$BASE/word/document.xml" ]] || { echo "Falta el documento base descomprimido en $BASE"; exit 1; }
mkdir -p "$SALIDA"; cd "$SALIDA"
case "$TIPO" in
    tf) unset DOC; export PRIMER_TITULO="1. Situación"; NOMBRE=TRABAJO_FINAL_SIG-CCR ;;
    dic) export DOC=dic PRIMER_TITULO="1. Introducción"; NOMBRE=Diccionario_de_datos_SIG-CCR ;;
    manual) export DOC=manual PRIMER_TITULO="1. Introducción" MANUAL_MD="$AQUI/manual/manual.md" MANUAL_IMG="${MANUAL_IMG:-$AQUI/manual/img}"; NOMBRE=Manual_de_usuario_SIG-CCR ;;
    *) echo "Tipo desconocido: $TIPO"; exit 1 ;;
esac
export ESTRUCTURA="$SALIDA/estructura_$TIPO.json"
LOG="$SALIDA/generar_$TIPO.log"; : > "$LOG"
echo '{}' > "paginas_$TIPO.json"
for n in 1 2 3 4 5; do
    python3 "$G/j21.py" "$BASE" "$SALIDA/xml_$TIPO" "$SALIDA/paginas_$TIPO.json" >> "$LOG" 2>&1 || { echo "Error en la generación: ver $LOG"; exit 1; }
    bash "$G/build.sh" "$SALIDA/xml_$TIPO" "$SALIDA/pase.docx"
    rm -rf pdf && soffice --headless --convert-to pdf --outdir pdf pase.docx >> "$LOG" 2>&1
    python3 "$G/paginas.py" pdf/pase.pdf "$ESTRUCTURA" "paginas_nuevas_$TIPO.json" >> "$LOG" 2>&1
    if cmp -s "paginas_$TIPO.json" "paginas_nuevas_$TIPO.json"; then
        python3 "$G/slim.py" pase.docx "$NOMBRE.docx"; cp pdf/pase.pdf "$NOMBRE.pdf"
        echo "Listo en el pase $n: $SALIDA/$NOMBRE.docx y .pdf"; exit 0
    fi
    cp "paginas_nuevas_$TIPO.json" "paginas_$TIPO.json"
done
echo "Los números de página no convergieron en 5 pases: ver $LOG"; exit 1
