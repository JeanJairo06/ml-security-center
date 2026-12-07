<?php

use App\Models\Person\Client;
use App\Models\Production\Order;
use App\Models\Products\Product;
use App\Models\Sale;
use App\Services\TenantManager;
use Illuminate\Support\Facades\DB;

if (! app()->environment('qa') || config('database.connections.mysql.database') !== 'oe604_fermenta_qa') {
    throw new RuntimeException('La conciliación solo admite la base MySQL QA.');
}
app(TenantManager::class)->setCompanyId(1);
$checks = [
    'product_updated' => Product::query()->whereKey(1)->value('name') === 'Producto QA A HTTP',
    'client_updated' => Client::query()->findOrFail(1)->person->last_name === 'Ficticio HTTP',
    'order_created' => Order::query()->count() === 1 && (float) Order::query()->first()->total_amount === 20.0,
    'sale_confirmed_and_paid' => Sale::query()->where('sale_status', 'confirmada')->where('payment_status', 'pagada')->count() === 1,
    'sale_amount' => (float) Sale::query()->firstOrFail()->total === 10.0,
    'stock_reconciled' => (float) Product::query()->whereKey(1)->value('stock') === 101.0,
    'stock_movements' => DB::table('stock_movements')->where('company_id', 1)->count() === 2,
    'no_failed_jobs' => DB::table('failed_jobs')->count() === 0,
];
echo json_encode(['postconditions' => $checks, 'all_passed' => ! in_array(false, $checks, true)], JSON_THROW_ON_ERROR).PHP_EOL;
if (in_array(false, $checks, true)) {
    exit(1);
}
