<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class ClassificationRun extends Model
{
    protected $table = 'classification_runs';

    public $timestamps = false;

    protected $fillable = [
        'occurred_at',
        'status',
        'prediction',
        'candidate_id',
        'bundle_version',
        'model_id',
        'contract_version',
        'http_status',
        'inference_ms',
        'processing_ms',
        'service_roundtrip_ms',
        'error_code',
    ];

    protected $casts = [
        'occurred_at' => 'immutable_datetime',
        'http_status' => 'integer',
        'inference_ms' => 'decimal:4',
        'processing_ms' => 'decimal:4',
        'service_roundtrip_ms' => 'decimal:4',
    ];

    protected $dateFormat = 'Y-m-d H:i:s.u';
}
