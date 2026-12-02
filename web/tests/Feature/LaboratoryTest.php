<?php

namespace Tests\Feature;

use Illuminate\Support\Facades\Http;
use Tests\TestCase;

class LaboratoryTest extends TestCase
{
    private const ENDPOINT = '/laboratorio/clasificar';

    private function payload(): array
    {
        return [
            'contract_version' => 'oe4.http.v1',
            'predictors' => [
                'method' => [
                    'state' => 'present',
                    'raw' => 'GET',
                ],
                'path' => [
                    'state' => 'present',
                    'raw' => '/productos',
                ],
                'query' => [
                    'state' => 'absent',
                    'raw' => null,
                ],
                'body' => [
                    'state' => 'absent',
                    'raw' => null,
                ],
            ],
        ];
    }

    protected function setUp(): void
    {
        parent::setUp();

        self::assertTrue($this->app->environment('testing'));

        config([
            'ml.url' => 'http://inference:8000',
        ]);

        Http::preventStrayRequests();
    }

    public function test_vista_laboratorio(): void
    {
        $this->get('/laboratorio')
            ->assertOk()
            ->assertSee('Laboratorio HTTP');
    }

    public function test_clasificacion_correcta(): void
    {
        Http::fake([
            'http://inference:8000/api/v1/classify'
                => Http::response([
                    'status' => 'ok',
                    'prediction' => 'benign',
                    'candidate_id' => 'F03',
                    'model_id' => 'M02',
                    'bundle_version' => '1.2',
                    'contract_version' => 'oe4.http.v1',
                    'timing' => [
                        'inference_ms' => 1.5,
                        'processing_ms' => 1.7,
                    ],
                ], 200),
        ]);

        $this->postJson(
            self::ENDPOINT,
            $this->payload()
        )
            ->assertOk()
            ->assertJsonPath('prediction', 'benign')
            ->assertJsonPath('candidate_id', 'F03')
            ->assertJsonPath('bundle_version', '1.2')
            ->assertJsonStructure([
                'timing' => [
                    'inference_ms',
                    'processing_ms',
                ],
                'service_roundtrip_ms',
            ]);

        Http::assertSentCount(1);
    }

    public function test_solicitud_invalida(): void
    {
        Http::fake([
            'http://inference:8000/api/v1/classify'
                => Http::response([
                    'detail' => 'Solicitud incompatible',
                ], 422),
        ]);

        $this->postJson(
            self::ENDPOINT,
            $this->payload()
        )->assertStatus(422);
    }

    public function test_motor_indisponible(): void
    {
        Http::fake([
            'http://inference:8000/api/v1/classify'
                => Http::failedConnection(),
        ]);

        $this->postJson(
            self::ENDPOINT,
            $this->payload()
        )->assertStatus(503);
    }

    public function test_error_motor(): void
    {
        Http::fake([
            'http://inference:8000/api/v1/classify'
                => Http::response([], 500),
        ]);

        $this->postJson(
            self::ENDPOINT,
            $this->payload()
        )->assertStatus(502);
    }

    public function test_respuesta_invalida(): void
    {
        Http::fake([
            'http://inference:8000/api/v1/classify'
                => Http::response([
                    'prediction' => 'invalid',
                ], 200),
        ]);

        $this->postJson(
            self::ENDPOINT,
            $this->payload()
        )->assertStatus(502);
    }

    public function test_formato_no_admitido(): void
    {
        $this->post(
            self::ENDPOINT,
            ['content' => 'texto']
        )->assertStatus(415);

        Http::assertNothingSent();
    }

    public function test_estado_motor_disponible(): void
    {
        Http::fake([
            'http://inference:8000/ready'
                => Http::response(['status' => 'ready'], 200),
        ]);

        $this->getJson('/laboratorio/estado')
            ->assertOk()
            ->assertJsonPath('status', 'ready');
    }

    public function test_estado_motor_indisponible(): void
    {
        Http::fake([
            'http://inference:8000/ready'
                => Http::response([], 503),
        ]);

        $this->getJson('/laboratorio/estado')
            ->assertStatus(503)
            ->assertJsonPath('status', 'unavailable');
    }

    public function test_estado_sin_conexion(): void
    {
        Http::fake([
            'http://inference:8000/ready'
                => Http::failedConnection(),
        ]);

        $this->getJson('/laboratorio/estado')
            ->assertStatus(503)
            ->assertJsonPath('status', 'unavailable');
    }
}
