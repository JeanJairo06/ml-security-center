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
            ->assertSee('local-admin');

        $this->withSession(['oe6_admin_authenticated' => true])
            ->patch(route('oe6.applications.status', 'int_0123456789abcdef0123456789abcdef'), ['status' => 'inactive'])
            ->assertRedirect(route('oe6.applications.index'));

        Http::assertSent(fn (ClientRequest $request): bool => $request->method() === 'PATCH'
            && str_ends_with($request->url(), '/v1/admin/applications/int_0123456789abcdef0123456789abcdef')
            && $request['status'] === 'inactive');
    }
}
