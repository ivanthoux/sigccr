# Generadores de los entregables en Word

El documento del Trabajo Final, el diccionario de datos y el manual de usuario se generan con estos scripts a partir de un documento base, para que cualquier versión pueda volver a armarse con los mismos índices, numeración y formato (K07). Antes de la versión 1.0.0 vivían fuera del repositorio.

| Ruta | Contenido |
|---|---|
| `generar.sh` | Arma un entregable en Word y PDF: `tf`, `dic` o `manual`. |
| `generador/j21.py` | Punto de entrada: aplica el contenido sobre el documento base y arma los índices general, de imágenes y de tablas, el resumen y la numeración (romana en las páginas preliminares y arábiga en el cuerpo). |
| `generador/contenido.py` | Cambios del contenido del Trabajo Final sobre la base: capítulos de Construcción, Transición, Pruebas, Cierre, Bibliografía y Anexo A (`j02b.py`, `j03.py`, `j04.py`, `j05.py`), y el retiro del diccionario de datos (`j12.py`). |
| `generador/docs_aparte.py` | Documentos aparte con el mismo formato: diccionario de datos (`j12.py`, `dic.json`) y manual de usuario (`manual.py`). |
| `generador/paginas.py` | Lee el PDF y calcula la página de cada título, imagen y tabla para los índices. |
| `generador/slim.py`, `build.sh` | Empaquetan el .docx y quitan las imágenes que ya no se usan. |
| `manual/manual.md` | Texto del manual de usuario, en un markdown acotado: títulos `#`, `##` y `###`, listas, notas `> **Importante:**`, tablas y capturas `![título](nombre)`. |

## Requisitos

- Python 3 con `lxml` y `Pillow`, LibreOffice (`soffice`) y `poppler-utils` (`pdfinfo` y `pdftotext`).
- **Documento base** (no se versiona por su tamaño, unos 24 MB): `TRABAJO_FINAL_v19.docx`, que está en la carpeta *Versiones del documento* del autor. Se descomprime en `docs/entregables/base/`:

  ```bash
  mkdir -p docs/entregables/base && unzip -q TRABAJO_FINAL_v19.docx -d docs/entregables/base
  ```

- **Capturas del manual**: las genera la batería de punta a punta (Actions → E2E → Run workflow con *capturas*) en la rama `capturas-manual`:

  ```bash
  mkdir -p docs/entregables/manual/img && git archive origin/capturas-manual | tar -x -C docs/entregables/manual/img
  ```

  Antes de publicar el manual, revisar que ninguna captura muestre una contraseña.

## Uso

```bash
bash docs/entregables/generar.sh tf       # Trabajo Final (unos 3 minutos)
bash docs/entregables/generar.sh dic      # Diccionario de datos
bash docs/entregables/generar.sh manual   # Manual de usuario
```

El resultado queda en `docs/entregables/salida/` (no se versiona), con el registro de cada ejecución. El script repite la generación hasta que los números de página de los índices coinciden con los del PDF, como máximo cinco pases. En Word, al abrir el documento, conviene actualizar los campos (Ctrl+E y F9) antes de exportar el PDF definitivo.

Los cambios de contenido se hacen en `contenido.py` y los `j*.py` para el Trabajo Final, y en `manual/manual.md` para el manual. Cada módulo verifica con `assert` que el texto que reemplaza sigue en el lugar esperado del documento base; si el base cambia, la generación se detiene en lugar de producir un documento incoherente.
