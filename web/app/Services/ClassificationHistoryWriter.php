<?php

namespace App\Services;

use App\Data\ClassificationRunData;
use App\Models\ClassificationRun;
use Illuminate\Support\Facades\Log;
use Throwable;

class ClassificationHistoryWriter
{
    public function record(ClassificationRunData $run): bool
    {
        try {
            ClassificationRun::query()->create($run->toArray());

            return true;
        } catch (Throwable) {
            try {
                Log::warning('Classification history persistence failed.', [
                    'code' => 'classification_history_write_failed',
                ]);
            } catch (Throwable) {
                return false;
            }

            return false;
        }
    }
}
