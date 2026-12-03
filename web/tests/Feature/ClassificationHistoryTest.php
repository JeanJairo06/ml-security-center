<?php

namespace Tests\Feature;

use App\Models\ClassificationRun;
use App\Services\ClassificationHistoryWriter;
use Illuminate\Database\QueryException;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Schema;
use Mockery;
use Tests\TestCase;

class ClassificationHistoryTest extends TestCase
{
    use RefreshDatabase;

    private const ENDPOINT = '/laboratorio/clasificar';

    protected function setUp(): void
    {
        parent::setUp();

        config(['ml.url' => 'http://inference:8000']);
        Http::preventStrayRequests();
    }

    public function test_successful_classification_persists_only_allowlisted_metadata(): void
    {
        Http::fake([
            'http://inference:8000/api/v1/classify' => Http::response([
                'status' => 'ok',
                'prediction' => 'benign',
                'candidate_id' => 'F03',
                'model_id' => 'M02',
                'bundle_version' => '1.2',
                'contract_version' => 'oe4.http.v1',
                'timing' => [
                    'inference_ms' => 1.23456,
                    'processing_ms' => 1.7,
                ],
            ], 200),
        ]);

        $response = $this->postJson(self::ENDPOINT, $this->payloadWithMarkers());

        $response->assertOk()
            ->assertJsonPath('prediction', 'benign')
            ->assertJsonPath('candidate_id', 'F03')
            ->assertJsonPath('bundle_version', '1.2')
            ->assertJsonStructure(['timing' => ['inference_ms', 'processing_ms'], 'service_roundtrip_ms']);

        $this->assertDatabaseCount('classification_runs', 1);

        $run = ClassificationRun::query()->sole();
        $this->assertSame('succeeded', $run->status);
        $this->assertSame('benign', $run->prediction);
        $this->assertSame('F03', $run->candidate_id);
        $this->assertSame('M02', $run->model_id);
        $this->assertSame('1.2', $run->bundle_version);
        $this->assertSame('oe4.http.v1', $run->contract_version);
        $this->assertSame('1.2346', $run->inference_ms);
        $this->assertNull($run->error_code);

        foreach (['PATH_MARKER_49a', 'QUERY_MARKER_49b', 'BODY_MARKER_49c'] as $marker) {
            $this->assertStringNotContainsString($marker, json_encode($run->getAttributes()));
        }

        Http::assertSentCount(1);
    }

    public function test_upstream_rejection_is_recorded_as_an_operational_rejection(): void
    {
        Http::fake([
            'http://inference:8000/api/v1/classify' => Http::response(['detail' => 'private detail'], 422),
        ]);

        $this->postJson(self::ENDPOINT, $this->payloadWithMarkers())
            ->assertStatus(422)
            ->assertExactJson(['message' => 'No se pudo clasificar la solicitud.']);

        $run = ClassificationRun::query()->sole();
        $this->assertSame('rejected', $run->status);
        $this->assertSame('request_rejected', $run->error_code);
        $this->assertSame(422, $run->http_status);
        $this->assertNull($run->prediction);
        $this->assertNull($run->inference_ms);
        $this->assertDatabaseMissing('classification_runs', ['error_code' => 'private detail']);
        Http::assertSentCount(1);
    }

    public function test_connection_failure_is_recorded_without_exception_details(): void
    {
        Http::fake([
            'http://inference:8000/api/v1/classify' => Http::failedConnection(),
        ]);

        $this->postJson(self::ENDPOINT, $this->payloadWithMarkers())
            ->assertStatus(503)
            ->assertExactJson(['message' => 'Motor de inferencia no disponible.']);

        $run = ClassificationRun::query()->sole();
        $this->assertSame('unavailable', $run->status);
        $this->assertSame('connection_failure', $run->error_code);
        $this->assertSame(503, $run->http_status);
        $this->assertNull($run->prediction);
        Http::assertSentCount(1);
    }

    public function test_upstream_failure_and_invalid_response_have_distinct_states(): void
    {
        Http::fake([
            'http://inference:8000/api/v1/classify' => Http::sequence()
                ->push(['detail' => 'not stored'], 500)
                ->push(['prediction' => 'unknown'], 200),
        ]);

        $this->postJson(self::ENDPOINT, $this->payloadWithMarkers())
            ->assertStatus(502)
            ->assertExactJson(['message' => 'No se pudo clasificar la solicitud.']);

        $this->postJson(self::ENDPOINT, $this->payloadWithMarkers())
            ->assertStatus(502)
            ->assertExactJson(['message' => 'Respuesta inválida del motor ML.']);

        $this->assertDatabaseCount('classification_runs', 2);
        $this->assertDatabaseHas('classification_runs', [
            'status' => 'failed',
            'error_code' => 'upstream_failure',
            'http_status' => 502,
        ]);
        $this->assertDatabaseHas('classification_runs', [
            'status' => 'invalid_response',
            'error_code' => 'invalid_response',
            'http_status' => 502,
        ]);
        Http::assertSentCount(2);
    }

    public function test_requests_rejected_before_inference_are_not_recorded(): void
    {
        $this->post(self::ENDPOINT, ['body' => 'BODY_MARKER_49c'])
            ->assertStatus(415);

        $this->call(
            'POST',
            self::ENDPOINT,
            [],
            [],
            [],
            ['CONTENT_TYPE' => 'application/json', 'HTTP_ACCEPT' => 'application/json'],
            str_repeat('x', 70559)
        )->assertStatus(413);

        $this->assertDatabaseCount('classification_runs', 0);
        Http::assertNothingSent();
    }

    public function test_persistence_failure_does_not_change_the_response_or_retry_inference(): void
    {
        Http::fake([
            'http://inference:8000/api/v1/classify' => Http::response([
                'status' => 'ok',
                'prediction' => 'sqli',
                'candidate_id' => 'F03',
                'model_id' => 'M02',
                'bundle_version' => '1.2',
                'contract_version' => 'oe4.http.v1',
                'timing' => ['inference_ms' => 2.0, 'processing_ms' => 2.3],
            ], 200),
        ]);

        $writer = Mockery::mock(ClassificationHistoryWriter::class);
        $writer->shouldReceive('record')->once()->andReturn(false);
        $this->app->instance(ClassificationHistoryWriter::class, $writer);

        $this->postJson(self::ENDPOINT, $this->payloadWithMarkers())
            ->assertOk()
            ->assertJsonPath('prediction', 'sqli')
            ->assertJsonStructure(['timing' => ['inference_ms', 'processing_ms'], 'service_roundtrip_ms']);

        Http::assertSentCount(1);
    }

    public function test_database_constraints_reject_values_outside_the_allowlist(): void
    {
        $this->expectException(QueryException::class);

        DB::table('classification_runs')->insert([
            'occurred_at' => now('UTC')->format('Y-m-d H:i:s.u'),
            'status' => 'succeeded',
            'prediction' => 'arbitrary',
            'http_status' => 200,
        ]);
    }

    public function test_migration_can_be_rolled_back_and_reapplied(): void
    {
        $migration = require database_path('migrations/2026_12_03_030206_create_classification_runs_table.php');

        $migration->down();
        $this->assertFalse(Schema::hasTable('classification_runs'));

        $migration->up();
        $this->assertTrue(Schema::hasTable('classification_runs'));
    }

    private function payloadWithMarkers(): array
    {
        return [
            'contract_version' => 'oe4.http.v1',
            'predictors' => [
                'method' => ['state' => 'present', 'raw' => 'GET'],
                'path' => ['state' => 'present', 'raw' => 'PATH_MARKER_49a'],
                'query' => ['state' => 'present', 'raw' => 'QUERY_MARKER_49b'],
                'body' => ['state' => 'present', 'raw' => 'BODY_MARKER_49c'],
            ],
        ];
    }
}
