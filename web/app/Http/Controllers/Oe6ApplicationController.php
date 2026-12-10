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

    public function detail(Request $request, string $integrationId): View
    {
        $filters = $request->validate([
            'period' => ['sometimes', 'string', 'in:24h,7d,30d,90d,all'],
            'page' => ['sometimes', 'integer', 'min:1', 'max:100000'],
        ]);
        $period = (string) ($filters['period'] ?? '7d');
        $page = (int) ($filters['page'] ?? 1);
        $query = http_build_query(['period' => $period, 'page' => $page]);

        try {
            $response = $this->adminRequest()->get(
                '/v1/admin/applications/'.rawurlencode($integrationId).'/observations?'.$query,
            );
            if ($response->status() === 404) {
                abort(404);
            }
            $data = $response->successful() ? $response->json() : null;
        } catch (ConnectionException) {
            $data = null;
        }

        return view('oe6.application-detail', [
            'detail' => is_array($data) ? $this->minimizedDetail($data, $integrationId) : null,
            'selectedPeriod' => $period,
            'periodLabels' => ['24h' => 'Últimas 24 horas', '7d' => 'Últimos 7 días', '30d' => 'Últimos 30 días', '90d' => 'Últimos 90 días', 'all' => 'Todo el historial'],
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

    /** @param array<string, mixed> $data
     * @return array<string, mixed>|null
     */
    private function minimizedDetail(array $data, string $requestedIntegrationId): ?array
    {
        $application = $data['application'] ?? null;
        $summary = $data['summary'] ?? null;
        $pagination = $data['pagination'] ?? null;
        if (! is_array($application) || ! is_array($summary) || ! is_array($pagination)
            || ! is_array($summary['states'] ?? null) || ! is_array($summary['predictions'] ?? null)
            || ! is_array($summary['error_codes'] ?? null) || ! is_array($summary['latency_ms'] ?? null)
            || ! is_array($data['history'] ?? null)
            || ($application['integration_id'] ?? null) !== $requestedIntegrationId) {
            return null;
        }

        $states = [];
        foreach (['queued', 'processing', 'succeeded', 'inference_failed', 'invalid_response', 'discarded', 'excluded'] as $state) {
            $states[$state] = max(0, (int) ($summary['states'][$state] ?? 0));
        }
        $predictions = [];
        foreach (['benign', 'sqli', 'xss'] as $label) {
            $predictions[$label] = max(0, (int) ($summary['predictions'][$label] ?? 0));
        }
        $errorCodes = [];
        foreach (['queue_full', 'queue_unavailable', 'inference_unavailable', 'inference_rejected', 'invalid_inference_response'] as $code) {
            $errorCodes[$code] = max(0, (int) ($summary['error_codes'][$code] ?? 0));
        }
        $exclusionReasons = [];
        foreach (is_array($summary['exclusion_reasons'] ?? null) ? $summary['exclusion_reasons'] : [] as $reason => $count) {
            if (is_string($reason) && preg_match('/^[a-z_]{1,64}$/D', $reason)) {
                $exclusionReasons[$reason] = max(0, (int) $count);
            }
        }
        $representationScopes = [];
        $scopeData = is_array($summary['representation_scopes'] ?? null) ? $summary['representation_scopes'] : [];
        foreach (['complete', 'partial', 'non_classifiable', 'unknown'] as $scope) {
            $representationScopes[$scope] = max(0, (int) ($scopeData[$scope] ?? 0));
        }
        $latencies = [];
        foreach (['inference_ms', 'queue_ms', 'processing_ms', 'worker_ms', 'observation_ms'] as $metric) {
            $value = $summary['latency_ms'][$metric] ?? [];
            $latencies[$metric] = [
                'samples' => max(0, (int) (is_array($value) ? ($value['samples'] ?? 0) : 0)),
                'mean_ms' => is_array($value) && is_numeric($value['mean_ms'] ?? null) ? (float) $value['mean_ms'] : null,
                'min_ms' => is_array($value) && is_numeric($value['min_ms'] ?? null) ? (float) $value['min_ms'] : null,
                'max_ms' => is_array($value) && is_numeric($value['max_ms'] ?? null) ? (float) $value['max_ms'] : null,
            ];
        }

        $history = [];
        foreach ($data['history'] as $row) {
            if (! is_array($row)) {
                continue;
            }
            $history[] = [
                'occurred_at' => is_string($row['occurred_at'] ?? null) ? $row['occurred_at'] : null,
                'completed_at' => is_string($row['completed_at'] ?? null) ? $row['completed_at'] : null,
                'status' => is_string($row['status'] ?? null) ? $row['status'] : 'unknown',
                'representation_scope' => in_array($row['representation_scope'] ?? null, ['complete', 'partial', 'non_classifiable', 'unknown'], true)
                    ? $row['representation_scope'] : 'unknown',
                'prediction' => in_array($row['prediction'] ?? null, ['benign', 'sqli', 'xss'], true) ? $row['prediction'] : null,
                'candidate_id' => is_string($row['candidate_id'] ?? null) ? $row['candidate_id'] : null,
                'model_id' => is_string($row['model_id'] ?? null) ? $row['model_id'] : null,
                'bundle_version' => is_string($row['bundle_version'] ?? null) ? $row['bundle_version'] : null,
                'contract_version' => is_string($row['contract_version'] ?? null) ? $row['contract_version'] : null,
                'inference_ms' => is_numeric($row['inference_ms'] ?? null) ? (float) $row['inference_ms'] : null,
                'queue_ms' => is_numeric($row['queue_ms'] ?? null) ? (float) $row['queue_ms'] : null,
                'processing_ms' => is_numeric($row['processing_ms'] ?? null) ? (float) $row['processing_ms'] : null,
                'worker_ms' => is_numeric($row['worker_ms'] ?? null) ? (float) $row['worker_ms'] : null,
                'observation_ms' => is_numeric($row['observation_ms'] ?? null) ? (float) $row['observation_ms'] : null,
                'error_code' => is_string($row['error_code'] ?? null) ? $row['error_code'] : null,
            ];
        }

        return [
            'application' => [
                'integration_id' => is_string($application['integration_id'] ?? null) ? $application['integration_id'] : '',
                'display_name' => is_string($application['display_name'] ?? null) ? $application['display_name'] : 'Aplicación',
                'status' => is_string($application['status'] ?? null) ? $application['status'] : 'unknown',
            ],
            'period' => is_string($data['period'] ?? null) ? $data['period'] : '7d',
            'summary' => [
                'observations' => max(0, (int) ($summary['observations'] ?? 0)),
                'classifications' => max(0, (int) ($summary['classifications'] ?? 0)),
                'errors' => max(0, (int) ($summary['errors'] ?? 0)),
                'excluded' => max(0, (int) ($summary['excluded'] ?? $states['excluded'])),
                'pending' => max(0, (int) ($summary['pending'] ?? ($states['queued'] + $states['processing']))),
                'states' => $states,
                'predictions' => $predictions,
                'error_codes' => $errorCodes,
                'exclusion_reasons' => $exclusionReasons,
                'representation_scopes' => $representationScopes,
                'latency_ms' => $latencies,
            ],
            'history' => $history,
            'pagination' => [
                'page' => max(1, (int) ($pagination['page'] ?? 1)),
                'per_page' => max(1, (int) ($pagination['per_page'] ?? 50)),
                'total' => max(0, (int) ($pagination['total'] ?? 0)),
                'has_previous' => (bool) ($pagination['has_previous'] ?? false),
                'has_next' => (bool) ($pagination['has_next'] ?? false),
            ],
        ];
    }
}
