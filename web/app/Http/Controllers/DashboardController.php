<?php

namespace App\Http\Controllers;

use App\Services\DashboardData;
use Illuminate\View\View;
use RuntimeException;

class DashboardController extends Controller
{
    public function __invoke(DashboardData $source): View
    {
        try {
            $data = $source->load();
        } catch (RuntimeException $error) {
            report($error);
            $data = null;
        }

        return view('welcome', ['dashboard' => $data]);
    }
}
