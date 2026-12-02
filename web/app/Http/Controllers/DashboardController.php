<?php

namespace App\Http\Controllers;

use App\Services\DashboardData;
use Illuminate\View\View;
use RuntimeException;

class DashboardController extends Controller
{
    public function __invoke(DashboardData $source): View
    {
        return $this->render('welcome', $source);
    }

    public function model(DashboardData $source): View
    {
        return $this->render('model.index', $source);
    }

    private function render(string $view, DashboardData $source): View
    {
        try {
            $data = $source->load();
        } catch (RuntimeException $error) {
            report($error);
            $data = null;
        }

        $number = static fn ($value, int $decimals = 0) => $value === null
            ? '—'
            : number_format((float) $value, $decimals, ',', ' ');
        $percent = static fn ($value, int $decimals = 2) => $value === null
            ? '—'
            : $number((float) $value * 100, $decimals).' %';

        return view($view, ['dashboard' => $data, 'number' => $number, 'percent' => $percent]);
    }
}
