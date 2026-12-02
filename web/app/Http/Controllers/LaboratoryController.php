<?php

namespace App\Http\Controllers;

use App\Services\InferenceService;
use Illuminate\Http\Client\ConnectionException;
use Illuminate\Http\Request;

class LaboratoryController extends Controller
{
    public function index()
    {
        return view('laboratory.index');
    }

    public function classify(
        Request $request,
        InferenceService $inference
    ) {
        if (!$request->isJson()) {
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

        try {
            $result = $inference->classify($content);

            if (!$result['successful']) {
                $status = $result['status_code'];

                return response()->json([
                    'message' => 'No se pudo clasificar la solicitud.',
                ], in_array($status, [413, 415, 422])
                    ? $status : 502);
            }

            $data = $result['data'];

            if (!is_array($data) || !in_array(
                $data['prediction'] ?? null,
                ['benign', 'sqli', 'xss'],
                true
            )) {
                return response()->json([
                    'message' => 'Respuesta inválida del motor ML.',
                ], 502);
            }

            $data['service_roundtrip_ms'] =
                $result['service_roundtrip_ms'];

            return response()->json($data);

        } catch (ConnectionException $exception) {
            return response()->json([
                'message' => 'Motor de inferencia no disponible.',
            ], 503);
        }
    }

    public function status(InferenceService $inference)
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