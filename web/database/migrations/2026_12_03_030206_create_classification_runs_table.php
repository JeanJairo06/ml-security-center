<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Support\Facades\DB;

return new class extends Migration
{
    public function up(): void
    {
        DB::statement(<<<'SQL'
            CREATE TABLE classification_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                occurred_at TEXT NOT NULL,
                status TEXT NOT NULL CHECK (status IN (
                    'succeeded', 'rejected', 'unavailable', 'failed', 'invalid_response'
                )),
                prediction TEXT NULL CHECK (
                    prediction IS NULL OR prediction IN ('benign', 'sqli', 'xss')
                ),
                candidate_id TEXT NULL CHECK (candidate_id IS NULL OR candidate_id = 'F03'),
                bundle_version TEXT NULL CHECK (bundle_version IS NULL OR bundle_version = '1.2'),
                model_id TEXT NULL CHECK (model_id IS NULL OR model_id = 'M02'),
                contract_version TEXT NULL CHECK (
                    contract_version IS NULL OR contract_version = 'oe4.http.v1'
                ),
                http_status INTEGER NULL CHECK (
                    http_status IS NULL OR http_status BETWEEN 100 AND 599
                ),
                inference_ms NUMERIC NULL CHECK (
                    inference_ms IS NULL OR (
                        inference_ms BETWEEN 0 AND 86400000
                        AND round(inference_ms, 4) = inference_ms
                    )
                ),
                processing_ms NUMERIC NULL CHECK (
                    processing_ms IS NULL OR (
                        processing_ms BETWEEN 0 AND 86400000
                        AND round(processing_ms, 4) = processing_ms
                    )
                ),
                service_roundtrip_ms NUMERIC NULL CHECK (
                    service_roundtrip_ms IS NULL OR (
                        service_roundtrip_ms BETWEEN 0 AND 86400000
                        AND round(service_roundtrip_ms, 4) = service_roundtrip_ms
                    )
                ),
                error_code TEXT NULL CHECK (error_code IS NULL OR error_code IN (
                    'request_rejected', 'connection_failure', 'upstream_failure', 'invalid_response'
                )),
                CHECK (
                    (status = 'succeeded' AND http_status = 200
                        AND prediction IS NOT NULL AND error_code IS NULL)
                    OR (status = 'rejected' AND http_status IN (413, 415, 422)
                        AND prediction IS NULL AND error_code = 'request_rejected')
                    OR (status = 'unavailable' AND http_status = 503
                        AND prediction IS NULL AND error_code = 'connection_failure')
                    OR (status = 'failed' AND http_status = 502
                        AND prediction IS NULL AND error_code = 'upstream_failure')
                    OR (status = 'invalid_response' AND http_status = 502
                        AND prediction IS NULL AND error_code = 'invalid_response')
                )
            )
            SQL);

        DB::statement(
            'CREATE INDEX classification_runs_occurred_at_id_index '
            .'ON classification_runs (occurred_at, id)'
        );
    }

    public function down(): void
    {
        DB::statement('DROP TABLE IF EXISTS classification_runs');
    }
};
