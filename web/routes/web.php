<?php

use App\Http\Controllers\LaboratoryController;
use Illuminate\Support\Facades\Route;

Route::get('/', function () {
    return view('welcome');
});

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
