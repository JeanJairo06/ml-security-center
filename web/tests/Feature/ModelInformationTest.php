<?php

namespace Tests\Feature;

use App\Services\DashboardData;
use Illuminate\Support\Facades\Http;
use Tests\TestCase;

class ModelInformationTest extends TestCase
{
    public function test_model_information_remains_available_without_an_inference_endpoint(): void
    {
        config(['ml.url' => 'http://127.0.0.1:1']);
        Http::preventStrayRequests();

        $response = $this->get(route('model.index'))
            ->assertOk()
            ->assertSee('F03 v1.2')
            ->assertSee('23 136')
            ->assertSee('LinearSVC')
            ->assertSee('Validación interna')
            ->assertSee('pendiente de cotejo')
            ->assertSee('Matriz de confusión')
            ->assertSee('27 207')
            ->assertSee('99,48 %')
            ->assertSee('0,6136 %')
            ->assertDontSee('Actualizar');

        $this->assertSame(1, substr_count($response->getContent(), '<h2>Ficha técnica</h2>'));

        Http::assertNothingSent();
    }

    public function test_model_information_handles_missing_and_altered_snapshot(): void
    {
        $this->app->instance(DashboardData::class, new DashboardData(resource_path('data/absent.json')));
        $this->assertUnavailable();

        $path = tempnam(sys_get_temp_dir(), 'dashboard-');
        try {
            file_put_contents($path, '{}');
            $this->app->instance(DashboardData::class, new DashboardData($path));
            $this->assertUnavailable();
        } finally {
            unlink($path);
        }
    }

    private function assertUnavailable(): void
    {
        $this->get(route('model.index'))
            ->assertOk()
            ->assertSee('role="alert"', false)
            ->assertSee('La información histórica del modelo no está disponible.')
            ->assertSee('Volver a Inicio')
            ->assertDontSee('Matriz de confusión');
    }
}
