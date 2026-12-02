<?php

namespace App\Services;

use RuntimeException;

final class DashboardData
{
    private const SHA256 = '9817d507123e7784dbdeafbda266e5cf7e0d5de691991871d4e8e0d80ab1f753';

    public function __construct(private readonly ?string $path = null) {}

    /** @return array<string, mixed> */
    public function load(): array
    {
        $path = $this->path ?? resource_path('data/dashboard-v1.json');

        if (! is_file($path) || ! is_readable($path)) {
            throw new RuntimeException('La fuente local del Dashboard no está disponible.');
        }

        $contents = file_get_contents($path);

        if ($contents === false || hash('sha256', $contents) !== self::SHA256) {
            throw new RuntimeException('La fuente local del Dashboard no coincide con su huella.');
        }

        $data = json_decode($contents, true, flags: JSON_THROW_ON_ERROR);

        if (($data['schema_version'] ?? null) !== 1) {
            throw new RuntimeException('La versión de datos del Dashboard no es compatible.');
        }

        return $data;
    }
}
