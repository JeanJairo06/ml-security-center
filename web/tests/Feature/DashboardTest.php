<?php

namespace Tests\Feature;

use App\Services\DashboardData;
use Tests\TestCase;

class DashboardTest extends TestCase
{
    public function test_home_renders_verified_aggregates_and_source_scope(): void
    {
        $this->get('/')
            ->assertOk()
            ->assertSee('Validación interna')
            ->assertSee('99,48 %')
            ->assertSee('Casos clasificados · Cobertura')
            ->assertSee('100 %')
            ->assertSee('27 207')
            ->assertSee('Omisiones estrictas')
            ->assertSee('0,6136 %')
            ->assertSee('Falsas alarmas')
            ->assertSee('0,3350 %')
            ->assertSee('326 960')
            ->assertSee('379,24')
            ->assertSee('0,7900')
            ->assertSee('pendiente de cotejo')
            ->assertSee(route('laboratory.index'))
            ->assertSee(route('oe6.applications.index'))
            ->assertSee(route('model.index'))
            ->assertSee('Ver ficha del modelo')
            ->assertDontSee('Rendimiento por clase')
            ->assertDontSee('Matriz de confusión')
            ->assertDontSee('Indicadores globales e intervalos de confianza');
    }

    public function test_primary_navigation_marks_the_current_destination(): void
    {
        foreach ([
            ['/', 'Inicio'],
            [route('model.index'), 'Modelo'],
            [route('laboratory.index'), 'Laboratorio HTTP'],
        ] as [$path, $label]) {
            $response = $this->get($path)->assertOk();
            preg_match_all('/<a\b(?=[^>]*aria-current="page")[^>]*>(.*?)<\/a>/s', $response->getContent(), $activeLinks);

            $this->assertCount(1, $activeLinks[1]);
            $this->assertStringContainsString($label, strip_tags($activeLinks[1][0]));
        }
    }

    public function test_home_handles_missing_and_invalid_snapshots(): void
    {
        $this->app->instance(DashboardData::class, new DashboardData(resource_path('data/ausente.json')));
        $this->assertDashboardUnavailable();

        $path = tempnam(sys_get_temp_dir(), 'dashboard-');
        try {
            file_put_contents($path, '{}');
            $this->app->instance(DashboardData::class, new DashboardData($path));
            $this->assertDashboardUnavailable();
        } finally {
            unlink($path);
        }
    }

    private function assertDashboardUnavailable(): void
    {
        $this->get('/')
            ->assertOk()
            ->assertSee('Los indicadores históricos no están disponibles.')
            ->assertSee(route('laboratory.index'))
            ->assertSee(route('model.index'))
            ->assertDontSee('326 960');
    }
}
