<?php

namespace App\Services;

use Illuminate\Support\Facades\Http;

class InferenceService
{
    public function classify(string $content): array
    {
        $start = hrtime(true);

        $response = Http::acceptJson()
            ->connectTimeout(config('ml.connect_timeout'))
            ->timeout(config('ml.timeout'))
            ->withOptions(['allow_redirects' => false])
            ->withBody($content, 'application/json')
            ->post(config('ml.url') . '/api/v1/classify');

        $elapsed = (hrtime(true) - $start) / 1_000_000;

        return [
            'successful' => $response->successful(),
            'status_code' => $response->status(),
            'data' => $response->json(),
            'service_roundtrip_ms' => round($elapsed, 4),
        ];
    }

    public function isReady(): bool
    {
        $response = Http::acceptJson()
            ->connectTimeout(config('ml.connect_timeout'))
            ->timeout(2)
            ->withOptions(['allow_redirects' => false])
            ->get(config('ml.url') . '/ready');

        return $response->successful()
            && $response->json('status') === 'ready';
    }
}
