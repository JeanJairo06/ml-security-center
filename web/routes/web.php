<?php

use App\Http\Controllers\DashboardController;
use App\Http\Controllers\LaboratoryController;
use App\Http\Controllers\Oe6AdminLoginController;
use App\Http\Controllers\Oe6ApplicationController;
use App\Http\Middleware\EnsureOe6Admin;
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

Route::get('/admin/ingreso', [Oe6AdminLoginController::class, 'show'])->name('oe6.admin.login');
Route::post('/admin/ingreso', [Oe6AdminLoginController::class, 'authenticate'])->name('oe6.admin.authenticate');

Route::middleware(EnsureOe6Admin::class)->prefix('aplicaciones')->name('oe6.applications.')->group(function () {
    Route::get('/', [Oe6ApplicationController::class, 'index'])->name('index');
    Route::get('/{integrationId}', [Oe6ApplicationController::class, 'detail'])
        ->where('integrationId', '[A-Za-z0-9_-]{1,80}')
        ->name('detail');
    Route::post('/', [Oe6ApplicationController::class, 'store'])->name('store');
    Route::patch('/{integrationId}/estado', [Oe6ApplicationController::class, 'updateStatus'])
        ->where('integrationId', '[A-Za-z0-9_-]{1,80}')
        ->name('status');
    Route::post('/salir', [Oe6AdminLoginController::class, 'logout'])->name('logout');
});
