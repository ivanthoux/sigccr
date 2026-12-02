<?php

declare(strict_types=1);

namespace App\Commands;

/** Lectura de los argumentos de los comandos auxiliares (geografia:importar, copias:descifrar). */
trait ArgumentosDeConsola
{
    /** Ruta escrita en la consola, tomada desde la raíz del proyecto: spark cambia el directorio de trabajo a public/. */
    protected static function rutaDelProyecto(string $ruta): string
    {
        return $ruta === '' || preg_match('#^([A-Za-z]:)?[\\\\/]#', $ruta) === 1 ? $ruta : ROOTPATH . $ruta;
    }

    /**
     * Valor de una opción escrita «--nombre valor» o «--nombre=valor». CodeIgniter no separa el «=»: guarda
     * «nombre=valor» como nombre de una opción sin valor.
     *
     * @param array<array-key, string|null> $params
     * @return string|null null si la opción no está; '' si está sin valor
     */
    protected static function opcion(array $params, string $nombre): ?string
    {
        foreach ($params as $clave => $valor) {
            if ($clave === $nombre) {
                return (string) ($valor ?? '');
            }
            if (is_string($clave) && str_starts_with($clave, $nombre . '=')) {
                return substr($clave, strlen($nombre) + 1);
            }
        }

        return null;
    }
}
