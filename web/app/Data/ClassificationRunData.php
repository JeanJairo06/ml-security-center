<?php

namespace App\Data;

use Carbon\CarbonImmutable;

final readonly class ClassificationRunData
{
    /**
     * @param  array<string, int|float|string|null>  $attributes
     */
    private function __construct(private array $attributes) {}

    /**
     * @param  array<string, mixed>  $response
     */
    public static function succeeded(array $response, mixed $roundtripMs): self
    {
        $timing = is_array($response['timing'] ?? null)
            ? $response['timing']
            : [];

        return self::make(
            status: 'succeeded',
            httpStatus: 200,
            prediction: in_array($response['prediction'] ?? null, ['benign', 'sqli', 'xss'], true)
                ? $response['prediction']
                : null,
            candidateId: self::allow($response['candidate_id'] ?? null, ['F03']),
            bundleVersion: self::allow($response['bundle_version'] ?? null, ['1.2']),
            modelId: self::allow($response['model_id'] ?? null, ['M02']),
            contractVersion: self::allow($response['contract_version'] ?? null, ['oe4.http.v1']),
            inferenceMs: self::duration($timing['inference_ms'] ?? null),
            processingMs: self::duration($timing['processing_ms'] ?? null),
            roundtripMs: self::duration($roundtripMs),
            errorCode: null,
        );
    }

    public static function rejected(int $httpStatus, mixed $roundtripMs): self
    {
        return self::make(
            status: 'rejected',
            httpStatus: $httpStatus,
            prediction: null,
            candidateId: null,
            bundleVersion: null,
            modelId: null,
            contractVersion: null,
            inferenceMs: null,
            processingMs: null,
            roundtripMs: self::duration($roundtripMs),
            errorCode: 'request_rejected',
        );
    }

    public static function unavailable(mixed $roundtripMs): self
    {
        return self::make(
            status: 'unavailable',
            httpStatus: 503,
            prediction: null,
            candidateId: null,
            bundleVersion: null,
            modelId: null,
            contractVersion: null,
            inferenceMs: null,
            processingMs: null,
            roundtripMs: self::duration($roundtripMs),
            errorCode: 'connection_failure',
        );
    }

    public static function failed(mixed $roundtripMs): self
    {
        return self::make(
            status: 'failed',
            httpStatus: 502,
            prediction: null,
            candidateId: null,
            bundleVersion: null,
            modelId: null,
            contractVersion: null,
            inferenceMs: null,
            processingMs: null,
            roundtripMs: self::duration($roundtripMs),
            errorCode: 'upstream_failure',
        );
    }

    public static function invalidResponse(mixed $roundtripMs): self
    {
        return self::make(
            status: 'invalid_response',
            httpStatus: 502,
            prediction: null,
            candidateId: null,
            bundleVersion: null,
            modelId: null,
            contractVersion: null,
            inferenceMs: null,
            processingMs: null,
            roundtripMs: self::duration($roundtripMs),
            errorCode: 'invalid_response',
        );
    }

    /**
     * @return array<string, int|float|string|null>
     */
    public function toArray(): array
    {
        return $this->attributes;
    }

    private static function make(
        string $status,
        int $httpStatus,
        ?string $prediction,
        ?string $candidateId,
        ?string $bundleVersion,
        ?string $modelId,
        ?string $contractVersion,
        ?float $inferenceMs,
        ?float $processingMs,
        ?float $roundtripMs,
        ?string $errorCode,
    ): self {
        return new self([
            'occurred_at' => CarbonImmutable::now('UTC')->format('Y-m-d H:i:s.u'),
            'status' => $status,
            'prediction' => $prediction,
            'candidate_id' => $candidateId,
            'bundle_version' => $bundleVersion,
            'model_id' => $modelId,
            'contract_version' => $contractVersion,
            'http_status' => $httpStatus,
            'inference_ms' => $inferenceMs,
            'processing_ms' => $processingMs,
            'service_roundtrip_ms' => $roundtripMs,
            'error_code' => $errorCode,
        ]);
    }

    /**
     * @param  list<string>  $allowed
     */
    private static function allow(mixed $value, array $allowed): ?string
    {
        return is_string($value) && in_array($value, $allowed, true)
            ? $value
            : null;
    }

    private static function duration(mixed $value): ?float
    {
        if ((! is_float($value) && ! is_int($value) && ! is_string($value)) || ! is_numeric($value)) {
            return null;
        }

        $duration = (float) $value;

        if (! is_finite($duration) || $duration < 0 || $duration > 86400000) {
            return null;
        }

        return round($duration, 4);
    }
}
