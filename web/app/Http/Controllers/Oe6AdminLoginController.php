<?php

namespace App\Http\Controllers;

use Illuminate\Http\RedirectResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Hash;
use Illuminate\Support\Facades\RateLimiter;
use Illuminate\View\View;

class Oe6AdminLoginController extends Controller
{
    public function show(): View
    {
        return view('oe6.login', ['configured' => (string) config('oe6.admin_password_hash') !== '']);
    }

    public function authenticate(Request $request): RedirectResponse
    {
        $request->validate(['password' => ['required', 'string', 'max:1024']]);
        $key = 'oe6-admin-login';

        if (RateLimiter::tooManyAttempts($key, 5)) {
            return back()->withErrors(['password' => 'Acceso temporalmente limitado. Inténtalo más tarde.']);
        }

        $hash = (string) config('oe6.admin_password_hash');
        if (! preg_match('~^\$2[ayb]\$\d{2}\$[./A-Za-z0-9]{53}$~D', $hash)
            || ! Hash::check((string) $request->input('password'), $hash)) {
            RateLimiter::hit($key, 60);

            return back()->withErrors(['password' => 'No se pudo validar el acceso.']);
        }

        RateLimiter::clear($key);
        $request->session()->regenerate();
        $request->session()->put('oe6_admin_authenticated', true);

        return redirect()->route('oe6.applications.index');
    }

    public function logout(Request $request): RedirectResponse
    {
        $request->session()->invalidate();
        $request->session()->regenerateToken();

        return redirect()->route('oe6.admin.login');
    }
}
