<?php

use App\Http\Controllers\DashboardController;
use App\Http\Controllers\LaboratoryController;
use Illuminate\Support\Facades\Route;

Route::get('/', DashboardController::class);

Route::get('/modelo', [DashboardController::class, 'model'])->name('model.index');

Route::get('/laboratorio', [
    LaboratoryController::class,
    'index',
])->name('laboratory.index');

Route::post('/laboratorio/clasificar', [
    LaboratoryController::class,
    'classify',
])->name('laboratory.classify');

Route::get('/laboratorio/estado', [
    LaboratoryController::class,
    'status',
])->name('laboratory.status');
