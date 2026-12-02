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
            ->assertSee('8 924')
            ->assertSee('9 036')
            ->assertSee('14 976')
            ->assertSee('3 195')
            ->assertSee('27 207')
            ->assertSee('0,6136 %')
            ->assertSee('326 960')
            ->assertSee('379,24')
            ->assertSee('0,7900')
            ->assertSee('pendiente de cotejo')
            ->assertSee(route('laboratory.index'));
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
            ->assertDontSee('326 960');
    }
}
