<?php

namespace App\Http\Controllers;

use App\Data\ClassificationRunData;
use App\Services\ClassificationHistoryWriter;
use App\Services\InferenceService;
use Illuminate\Http\Client\ConnectionException;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\View\View;

class LaboratoryController extends Controller
{
    public function index(): View
    {
        return view('laboratory.index');
    }

    public function classify(
        Request $request,
        InferenceService $inference,
        ClassificationHistoryWriter $history
    ): JsonResponse {
        if (! $request->isJson()) {
            return response()->json([
                'message' => 'Se requiere un mensaje JSON.',
            ], 415);
        }

        $content = $request->getContent();

        if (strlen($content) > 70558) {
            return response()->json([
                'message' => 'Mensaje demasiado grande.',
            ], 413);
        }

        $attemptStartedAt = hrtime(true);

        try {
            $result = $inference->classify($content);

            if (! $result['successful']) {
                $upstreamStatus = $result['status_code'];
                $status = in_array($upstreamStatus, [413, 415, 422], true)
                    ? $upstreamStatus
                    : 502;

                if ($status === 502) {
                    $history->record(ClassificationRunData::failed(
                        $result['service_roundtrip_ms'] ?? null
                    ));
                } else {
                    $history->record(ClassificationRunData::rejected(
                        $status,
                        $result['service_roundtrip_ms'] ?? null
                    ));
                }

                return response()->json([
                    'message' => 'No se pudo clasificar la solicitud.',
                ], $status);
            }

            $data = $result['data'];

            if (! is_array($data) || ! in_array(
                $data['prediction'] ?? null,
                ['benign', 'sqli', 'xss'],
                true
            )) {
                $history->record(ClassificationRunData::invalidResponse(
                    $result['service_roundtrip_ms'] ?? null
                ));

                return response()->json([
                    'message' => 'Respuesta inválida del motor ML.',
                ], 502);
            }

            $history->record(ClassificationRunData::succeeded(
                $data,
                $result['service_roundtrip_ms'] ?? null
            ));

            $data['service_roundtrip_ms'] =
                $result['service_roundtrip_ms'];

            return response()->json($data);

        } catch (ConnectionException) {
            $history->record(ClassificationRunData::unavailable(
                round((hrtime(true) - $attemptStartedAt) / 1_000_000, 4)
            ));

            return response()->json([
                'message' => 'Motor de inferencia no disponible.',
            ], 503);
        }
    }

    public function status(InferenceService $inference): JsonResponse
    {
        try {
            $ready = $inference->isReady();
        } catch (ConnectionException $exception) {
            $ready = false;
        }

        return response()->json([
            'status' => $ready ? 'ready' : 'unavailable',
        ], $ready ? 200 : 503)
            ->header('Cache-Control', 'no-store');
    }
}
