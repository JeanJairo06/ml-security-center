<?php

namespace App\Http\Controllers;

use Illuminate\Http\Client\ConnectionException;
use Illuminate\Http\Client\PendingRequest;
use Illuminate\Http\RedirectResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Http;
use Illuminate\View\View;

class Oe6ApplicationController extends Controller
{
    public function index(): View
    {
        try {
            $response = $this->adminRequest()->get('/v1/admin/applications');
            $data = $response->successful() ? $response->json() : null;
        } catch (ConnectionException) {
            $data = null;
        }

        return view('oe6.applications', [
            'applications' => is_array($data['applications'] ?? null) ? $data['applications'] : null,
            'audit' => is_array($data['audit'] ?? null) ? $data['audit'] : [],
            'oneTimeCredential' => null,
        ]);
    }

    public function store(Request $request): View|RedirectResponse
    {
        $validated = $request->validate([
            'display_name' => ['required', 'string', 'min:2', 'max:100', 'regex:/^[\pL\pN][\pL\pN _.-]{1,99}$/u'],
            'authorization_confirmed' => ['required', 'accepted'],
        ]);
        $validated['authorization_confirmed'] = true;

        try {
            $response = $this->adminRequest()->post('/v1/admin/applications', $validated);
        } catch (ConnectionException) {
            return back()->withErrors(['applications' => 'No está disponible el servicio local de administración.']);
        }

        if (! $response->successful()) {
            return back()->withErrors(['applications' => 'No se pudo registrar la aplicación autorizada.']);
        }

        $credential = $response->json();
        if (! is_array($credential)
            || ! preg_match('/^int_[0-9a-f]{32}$/D', (string) ($credential['integration_id'] ?? ''))
            || ! preg_match('/^[0-9a-f]{64}$/D', (string) ($credential['integration_key'] ?? ''))
            || ($credential['status'] ?? null) !== 'active') {
            return back()->withErrors(['applications' => 'La respuesta de registro no es válida.']);
        }

        $overview = $this->overview();

        return view('oe6.applications', [
            'applications' => $overview['applications'],
            'audit' => $overview['audit'],
            'oneTimeCredential' => is_array($credential) ? $credential : null,
        ]);
    }

    public function updateStatus(Request $request, string $integrationId): RedirectResponse
    {
        $validated = $request->validate(['status' => ['required', 'in:active,inactive,revoked']]);

        try {
            $response = $this->adminRequest()->patch('/v1/admin/applications/'.$integrationId, $validated);
        } catch (ConnectionException) {
            return back()->withErrors(['applications' => 'No está disponible el servicio local de administración.']);
        }

        if (! $response->successful()) {
            return back()->withErrors(['applications' => 'No se pudo cambiar el estado. Una identidad revocada no puede reactivarse.']);
        }

        return redirect()->route('oe6.applications.index')->with('status', 'Estado de integración actualizado.');
    }

    /** @return array{applications: array<int, array<string, mixed>>|null, audit: array<int, array<string, mixed>>} */
    private function overview(): array
    {
        try {
            $response = $this->adminRequest()->get('/v1/admin/applications');
            $data = $response->successful() ? $response->json() : null;
        } catch (ConnectionException) {
            $data = null;
        }

        return [
            'applications' => is_array($data['applications'] ?? null) ? $data['applications'] : null,
            'audit' => is_array($data['audit'] ?? null) ? $data['audit'] : [],
        ];
    }

    private function adminRequest(): PendingRequest
    {
        return Http::baseUrl((string) config('oe6.admin_api_url'))
            ->withHeaders(['X-OE6-Admin-Key' => (string) config('oe6.admin_api_token')])
            ->withOptions(['allow_redirects' => false])
            ->acceptJson()
            ->timeout(2);
    }
}
