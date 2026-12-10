<?php

namespace Tests\Feature;

use Illuminate\Http\Client\Request as ClientRequest;
use Illuminate\Support\Facades\Http;
use Tests\TestCase;

class Oe6ApplicationManagementTest extends TestCase
{
    protected function setUp(): void
    {
        parent::setUp();
        config([
            'oe6.admin_password_hash' => password_hash('admin-passphrase-test', PASSWORD_BCRYPT),
            'oe6.admin_api_token' => str_repeat('c', 64),
            'oe6.admin_api_url' => 'http://observation-collector:8090',
        ]);
    }

    public function test_application_administration_requires_an_authenticated_local_admin(): void
    {
        Http::preventStrayRequests();

        $this->get(route('oe6.applications.index'))
            ->assertRedirect(route('oe6.admin.login'));
        $this->post(route('oe6.applications.store'), ['display_name' => 'Aplicación ficticia'])
            ->assertRedirect(route('oe6.admin.login'));
        $this->assertGuest();
        Http::assertNothingSent();
    }

    public function test_application_detail_requires_the_existing_admin_session(): void
    {
        Http::preventStrayRequests();

        $this->get(route('oe6.applications.detail', 'int_0123456789abcdef0123456789abcdef'))
            ->assertRedirect(route('oe6.admin.login'));

        Http::assertNothingSent();
    }

    public function test_application_card_links_to_detail(): void
    {
        Http::fake(['*' => Http::response([
            'applications' => [[
                'integration_id' => 'int_0123456789abcdef0123456789abcdef', 'display_name' => 'QA ficticia',
                'status' => 'active', 'availability' => 'habilitada', 'observations' => 0,
                'classifications' => 0, 'errors' => 0, 'last_observation_at' => null,
            ]],
            'audit' => [],
        ], 200)]);

        $this->withSession(['oe6_admin_authenticated' => true])
            ->get(route('oe6.applications.index'))
            ->assertOk()
            ->assertSee(route('oe6.applications.detail', 'int_0123456789abcdef0123456789abcdef'))
            ->assertSee('Ver resultados y actividad');
    }

    public function test_application_detail_renders_scoped_aggregates_filters_and_minimized_history(): void
    {
        $integrationId = 'int_0123456789abcdef0123456789abcdef';
        Http::fake([
            '*/v1/admin/applications/'.$integrationId.'/observations?*' => Http::response([
                'application' => ['integration_id' => $integrationId, 'display_name' => 'QA ficticia', 'status' => 'revoked'],
                'period' => '30d',
                'summary' => [
                    'observations' => 4, 'classifications' => 2, 'errors' => 1, 'excluded' => 1, 'pending' => 0,
                    'states' => ['queued' => 0, 'processing' => 0, 'succeeded' => 2, 'inference_failed' => 1, 'invalid_response' => 0, 'discarded' => 0, 'excluded' => 1],
                    'predictions' => ['benign' => 1, 'sqli' => 1, 'xss' => 0],
                    'error_codes' => ['inference_unavailable' => 1],
                    'exclusion_reasons' => ['query_key_excluded' => 1],
                    'representation_scopes' => ['complete' => 0, 'partial' => 2, 'non_classifiable' => 1, 'unknown' => 1],
                    'latency_ms' => [
                        'inference_ms' => ['samples' => 2, 'mean_ms' => 1.5, 'min_ms' => 1.0, 'max_ms' => 2.0],
                        'queue_ms' => ['samples' => 2, 'mean_ms' => 4.0, 'min_ms' => 3.0, 'max_ms' => 5.0],
                        'processing_ms' => ['samples' => 2, 'mean_ms' => 2.5, 'min_ms' => 2.0, 'max_ms' => 3.0],
                        'worker_ms' => ['samples' => 2, 'mean_ms' => 6.0, 'min_ms' => 5.0, 'max_ms' => 7.0],
                        'observation_ms' => ['samples' => 2, 'mean_ms' => 8.0, 'min_ms' => 7.0, 'max_ms' => 9.0],
                    ],
                ],
                'history' => [[
                    'occurred_at' => '2026-12-09T12:00:00+00:00', 'completed_at' => '2026-12-09T12:00:00+00:00',
                    'status' => 'succeeded', 'prediction' => 'sqli', 'candidate_id' => 'F03', 'model_id' => 'M02',
                    'bundle_version' => '1.2', 'contract_version' => 'oe4.http.v1', 'inference_ms' => 1.0,
                    'queue_ms' => 3.0, 'processing_ms' => 2.0, 'worker_ms' => 5.0, 'observation_ms' => 7.0,
                    'representation_scope' => 'partial',
                    'error_code' => null, 'request_uri' => '/products?token=private', 'headers' => ['Cookie' => 'private'],
                ], [
                    'occurred_at' => '2026-12-09T12:00:01+00:00', 'completed_at' => '2026-12-09T12:00:01+00:00',
                    'status' => 'excluded', 'prediction' => null, 'representation_scope' => 'non_classifiable',
                    'error_code' => 'query_key_excluded',
                ]],
                'pagination' => ['page' => 2, 'per_page' => 50, 'total' => 51, 'has_previous' => true, 'has_next' => false],
                'secret_extra' => 'must-not-render',
            ], 200),
        ]);

        $response = $this->withSession(['oe6_admin_authenticated' => true])
            ->get(route('oe6.applications.detail', ['integrationId' => $integrationId, 'period' => '30d', 'page' => 2]));

        $response->assertOk()
            ->assertSee('QA ficticia')
            ->assertSee('Revocada')
            ->assertSee('3')
            ->assertSee('Predicción SQLi')
            ->assertSee('1 predicción')
            ->assertSee('Fallo de inferencia')
            ->assertSee('Excluida')
            ->assertSee('Excluidas / no clasificables')
            ->assertSee('Motivos de exclusión')
            ->assertSee('query_key_excluded')
            ->assertSee('Parcial')
            ->assertSee('Espera en cola')
            ->assertSee('4,0000')
            ->assertSee('Historial minimizado')
            ->assertSee('Las clasificaciones son predicciones')
            ->assertSee('data-refresh-interval-ms="2000"', false)
            ->assertSee('data-testid="observation-refresh-toggle"', false)
            ->assertSee('Pausar actualización automática')
            ->assertSee('name="page" value="2"', false)
            ->assertSee('data-period="30d"', false)
            ->assertSee('data-page="2"', false)
            ->assertDontSee('/products?token=private')
            ->assertDontSee('Cookie')
            ->assertDontSee('must-not-render');

        Http::assertSent(function (ClientRequest $request) use ($integrationId): bool {
            $query = [];
            parse_str((string) parse_url($request->url(), PHP_URL_QUERY), $query);

            return $request->method() === 'GET'
                && str_contains($request->url(), '/v1/admin/applications/'.$integrationId.'/observations')
                && $query === ['period' => '30d', 'page' => '2']
                && $request->hasHeader('X-OE6-Admin-Key', str_repeat('c', 64));
        });
    }

    public function test_application_detail_validates_period_without_calling_collector(): void
    {
        Http::preventStrayRequests();

        $this->withSession(['oe6_admin_authenticated' => true])
            ->get(route('oe6.applications.detail', [
                'integrationId' => 'int_0123456789abcdef0123456789abcdef', 'period' => 'unbounded',
            ]))
            ->assertSessionHasErrors('period');

        Http::assertNothingSent();
    }

    public function test_application_detail_returns_not_found_for_unknown_integration(): void
    {
        Http::fake(['*' => Http::response(['error' => 'not_found'], 404)]);

        $this->withSession(['oe6_admin_authenticated' => true])
            ->get(route('oe6.applications.detail', 'int_0123456789abcdef0123456789abcdef'))
            ->assertNotFound();
    }

    public function test_application_detail_rejects_a_response_for_a_different_integration(): void
    {
        Http::fake(['*' => Http::response([
            'application' => ['integration_id' => 'int_aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa', 'display_name' => 'Otra aplicación', 'status' => 'active'],
            'summary' => [], 'history' => [], 'pagination' => [],
        ], 200)]);

        $this->withSession(['oe6_admin_authenticated' => true])
            ->get(route('oe6.applications.detail', 'int_0123456789abcdef0123456789abcdef'))
            ->assertOk()
            ->assertSee('No están disponibles los resultados')
            ->assertDontSee('Otra aplicación');
    }

    public function test_application_detail_can_present_authorized_historical_aggregates_without_inventing_event_rows(): void
    {
        $evidencePath = dirname(__DIR__, 3).'/reports/oe6/oe603_integracion_20261207.json';
        $evidence = json_decode(file_get_contents($evidencePath), true, flags: JSON_THROW_ON_ERROR);
        $application = $evidence['dashboard_and_database_reconciliation'][0];
        $integrationId = 'int_historical_fixture_a';
        $states = ['queued' => 0, 'processing' => 0, 'succeeded' => $application['classifications'],
            'inference_failed' => 0, 'invalid_response' => 0, 'discarded' => 0];
        $latency = ['samples' => 0, 'mean_ms' => null, 'min_ms' => null, 'max_ms' => null];

        Http::fake(['*' => Http::response([
            'application' => ['integration_id' => $integrationId, 'display_name' => 'Integración histórica A', 'status' => 'revoked'],
            'period' => 'all',
            'summary' => [
                'observations' => $application['observations'], 'classifications' => $application['classifications'],
                'errors' => $application['processing_errors'], 'states' => $states,
                'predictions' => ['benign' => $application['benign'], 'sqli' => 0, 'xss' => 0],
                'error_codes' => [],
                'latency_ms' => array_fill_keys(['inference_ms', 'queue_ms', 'processing_ms', 'worker_ms', 'observation_ms'], $latency),
            ],
            'history' => [],
            'pagination' => ['page' => 1, 'per_page' => 50, 'total' => $application['observations'], 'has_previous' => false, 'has_next' => false],
        ], 200)]);

        $this->withSession(['oe6_admin_authenticated' => true])
            ->get(route('oe6.applications.detail', ['integrationId' => $integrationId, 'period' => 'all']))
            ->assertOk()
            ->assertSee('Integración histórica A')
            ->assertSee((string) $application['observations'])
            ->assertSee((string) $application['classifications'])
            ->assertSee('2 predicciones')
            ->assertSee('Muestras')
            ->assertSee('no se reconstruyen eventos a partir de agregados');
    }

    public function test_registration_requires_explicit_authorization_and_a_non_personal_alias(): void
    {
        Http::preventStrayRequests();

        $this->withSession(['oe6_admin_authenticated' => true])
            ->from(route('oe6.applications.index'))
            ->post(route('oe6.applications.store'), [
                'display_name' => 'persona@example.test',
                'authorization_confirmed' => true,
            ])
            ->assertSessionHasErrors('display_name');

        $this->withSession(['oe6_admin_authenticated' => true])
            ->from(route('oe6.applications.index'))
            ->post(route('oe6.applications.store'), ['display_name' => 'QA Ficticia'])
            ->assertSessionHasErrors('authorization_confirmed');

        Http::assertNothingSent();
    }

    public function test_login_registers_application_and_displays_generated_key_once(): void
    {
        Http::fake(function (ClientRequest $request) {
            if ($request->method() === 'POST') {
                return Http::response([
                    'integration_id' => 'int_0123456789abcdef0123456789abcdef',
                    'display_name' => 'Aplicación QA ficticia',
                    'status' => 'active',
                    'integration_key' => str_repeat('d', 64),
                ], 201);
            }

            return Http::response(['applications' => [], 'audit' => []], 200);
        });

        $this->post(route('oe6.admin.authenticate'), ['password' => 'incorrecta'])
            ->assertSessionHasErrors('password');
        $this->assertGuest();

        $this->post(route('oe6.admin.authenticate'), ['password' => 'admin-passphrase-test'])
            ->assertRedirect(route('oe6.applications.index'));

        $this->post(route('oe6.applications.store'), ['display_name' => 'Aplicación QA ficticia', 'authorization_confirmed' => true])
            ->assertOk()
            ->assertSee('Identidad generada · mostrar una sola vez')
            ->assertSee(str_repeat('d', 64))
            ->assertSee('Solo se conserva su huella');

        $this->get(route('oe6.applications.index'))
            ->assertOk()
            ->assertDontSee(str_repeat('d', 64));

        Http::assertSent(function (ClientRequest $request): bool {
            return $request->method() === 'POST'
                && $request->url() === 'http://observation-collector:8090/v1/admin/applications'
                && $request->hasHeader('X-OE6-Admin-Key', str_repeat('c', 64))
                && $request['display_name'] === 'Aplicación QA ficticia'
                && $request['authorization_confirmed'] === true;
        });
    }

    public function test_application_dashboard_shows_only_aggregates_and_can_change_status(): void
    {
        Http::fake(function (ClientRequest $request) {
            if ($request->method() === 'PATCH') {
                return Http::response(['status' => 'inactive'], 200);
            }

            return Http::response([
                'applications' => [[
                    'integration_id' => 'int_0123456789abcdef0123456789abcdef',
                    'display_name' => 'QA ficticia',
                    'status' => 'active',
                    'availability' => 'habilitada',
                    'observations' => 7,
                    'classifications' => 6,
                    'errors' => 1,
                    'excluded' => 2,
                    'pending' => 3,
                    'last_observation_at' => '2026-12-06T12:00:00+00:00',
                ]],
                'audit' => [[
                    'integration_id' => 'int_0123456789abcdef0123456789abcdef',
                    'actor_id' => 'local-admin',
                    'action' => 'registered',
                    'occurred_at' => '2026-12-06T12:00:00+00:00',
                    'previous_status' => null,
                    'new_status' => 'active',
                ]],
            ], 200);
        });

        $this->withSession(['oe6_admin_authenticated' => true])
            ->get(route('oe6.applications.index'))
            ->assertOk()
            ->assertSee('QA ficticia')
            ->assertSee('Observaciones')
            ->assertSee('7')
            ->assertSee('6')
            ->assertSee('1')
            ->assertSee('Excluidas')
            ->assertSee('2')
            ->assertSee('Pendientes')
            ->assertSee('3')
            ->assertSee('local-admin');

        $this->withSession(['oe6_admin_authenticated' => true])
            ->patch(route('oe6.applications.status', 'int_0123456789abcdef0123456789abcdef'), ['status' => 'inactive'])
            ->assertRedirect(route('oe6.applications.index'));

        Http::assertSent(fn (ClientRequest $request): bool => $request->method() === 'PATCH'
            && str_ends_with($request->url(), '/v1/admin/applications/int_0123456789abcdef0123456789abcdef')
            && $request['status'] === 'inactive');
    }
}
