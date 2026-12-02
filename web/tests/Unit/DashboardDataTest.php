<?php

namespace Tests\Unit;

use App\Services\DashboardData;
use RuntimeException;
use Tests\TestCase;

class DashboardDataTest extends TestCase
{
    public function test_matrix_reconciles_with_official_counts_rates_and_intervals(): void
    {
        $prediction = (new DashboardData)->load()['predictive'];
        $matrix = $prediction['matrix'];
        $counts = $prediction['counts'];
        $total = array_sum(array_map('array_sum', $matrix));
        $diagonal = 0;
        $derived = [];
        $weightedF1 = 0.0;

        self::assertSame(['benign', 'sqli', 'xss'], $prediction['rows']);
        self::assertSame(['benign', 'sqli', 'xss', 'abstained', 'error'], $prediction['columns']);
        self::assertCount(3, $matrix);
        self::assertSame($total, $counts['total']);
        foreach ($prediction['rows'] as $i => $class) {
            self::assertCount(5, $matrix[$i]);
            $support = array_sum($matrix[$i]);
            $predicted = array_sum(array_column($matrix, $i));
            $tp = $matrix[$i][$i];
            $fp = $predicted - $tp;
            $fn = $support - $tp;

            self::assertSame([
                'support' => $support,
                'predicted' => $predicted,
                'tp' => $tp,
                'fp' => $fp,
                'fn' => $fn,
                'tn' => $total - $tp - $fp - $fn,
            ], $prediction['classes'][$class]);

            $derived[$class.'.precision'] = $tp / $predicted;
            $derived[$class.'.recall'] = $tp / $support;
            $derived[$class.'.f1'] = 2 * $tp / ($support + $predicted);
            $derived[$class.'.fpr'] = $fp / ($total - $support);
            $derived[$class.'.fnr'] = $fn / $support;
            $weightedF1 += $derived[$class.'.f1'] * $support / $total;
            $diagonal += $tp;

            foreach ($matrix[$i] as $j => $cell) {
                self::assertIsInt($cell);
                self::assertGreaterThanOrEqual(0, $cell);
                self::assertEqualsWithDelta($cell / $support, (float) $prediction['normalized_matrix'][$i][$j], 1e-14);
            }
        }

        $abstentions = array_sum(array_column($matrix, 3));
        $errors = array_sum(array_column($matrix, 4));
        $missed = $matrix[1][0] + $matrix[2][0];
        $missedEffective = $missed + array_sum(array_slice($matrix[1], 3)) + array_sum(array_slice($matrix[2], 3));
        $falseAlarms = $matrix[0][1] + $matrix[0][2];
        $attackSupport = array_sum($matrix[1]) + array_sum($matrix[2]);
        self::assertSame($diagonal, $counts['correct']);
        self::assertSame($abstentions, $counts['abstentions']);
        self::assertSame($errors, $counts['errors']);
        self::assertSame($total - $abstentions - $errors, $counts['classified']);
        self::assertSame($missed, $counts['missed_strict']);
        self::assertSame($missedEffective, $counts['missed_effective']);
        self::assertSame($falseAlarms, $counts['false_alarms']);

        foreach (['f1', 'precision', 'recall'] as $rate) {
            $derived['macro_'.$rate] = array_sum(array_map(fn ($class) => $derived[$class.'.'.$rate], $prediction['rows'])) / 3;
        }

        $derived += [
            'accuracy' => $diagonal / $total,
            'weighted_f1' => $weightedF1,
            'balanced_accuracy' => $derived['macro_recall'],
            'far' => $falseAlarms / array_sum($matrix[0]),
            'coverage' => $counts['classified'] / $total,
            'omission_strict' => $missed / $attackSupport,
            'omission_effective' => $missedEffective / $attackSupport,
            'abstention_rate' => $abstentions / $total,
            'error_rate' => $errors / $total,
        ];

        self::assertCount(count($derived), $prediction['rates']);
        foreach ($derived as $name => $expected) {
            $rate = $prediction['rates'][$name];
            self::assertEqualsWithDelta($expected, (float) $rate['value'], 1e-14, $name);
            self::assertGreaterThanOrEqual(0, (float) $rate['ci95'][0]);
            self::assertLessThanOrEqual(1, (float) $rate['ci95'][1]);
            self::assertLessThanOrEqual($expected + 1e-14, (float) $rate['ci95'][0]);
            self::assertGreaterThanOrEqual($expected - 1e-14, (float) $rate['ci95'][1]);
            self::assertSame(2000, $rate['replicates']);
        }
    }

    public function test_projection_preserves_zero_null_and_absent_fields(): void
    {
        $data = (new DashboardData)->load();

        self::assertSame(1, $data['schema_version']);
        self::assertSame('0', $data['predictive']['rates']['error_rate']['value']);
        self::assertSame(['value' => null, 'state' => 'null'], $data['predictive']['execution_lock']);
        self::assertArrayNotHasKey('ci95', $data['fi06']['scenarios'][0]['metrics']);
        self::assertSame('0.6853438400000001', $data['fi06']['scenarios'][0]['metrics']['pipeline_mean']);
        self::assertSame(326960, $data['mvp0504']['total_requests']);
        self::assertSame(0, $data['mvp0504']['total_errors']);
    }

    public function test_missing_source_is_rejected(): void
    {
        $this->expectException(RuntimeException::class);
        $this->expectExceptionMessage('no está disponible');

        (new DashboardData(resource_path('data/absent.json')))->load();
    }

    public function test_changed_source_is_rejected(): void
    {
        $path = tempnam(sys_get_temp_dir(), 'dashboard-');
        try {
            $data = (new DashboardData)->load();
            $data['predictive']['matrix'][0][0]--;
            file_put_contents($path, json_encode($data, JSON_THROW_ON_ERROR));

            $this->expectException(RuntimeException::class);
            $this->expectExceptionMessage('no coincide con su huella');
            (new DashboardData($path))->load();
        } finally {
            unlink($path);
        }
    }
}
