<?php

use Illuminate\Support\Facades\DB;

if (! app()->environment('qa') || config('database.connections.mysql.database') !== 'oe604_fermenta_qa') {
    throw new RuntimeException('Solo se admite la base QA autorizada.');
}
$checks = [
    'single_company' => DB::table('companies')->count() === 1,
    'single_user' => DB::table('users')->count() === 1,
    'three_products_including_bakery_fixture' => DB::table('products')->count() === 3,
    'original_product' => DB::table('products')->where('id', 1)->value('name') === 'Producto QA A',
    'initial_stock' => (float) DB::table('products')->where('id', 1)->value('stock') === 100.0,
    'no_orders' => DB::table('orders')->count() === 0,
    'no_sales' => DB::table('sales')->count() === 0,
    'no_stock_movements' => DB::table('stock_movements')->count() === 0,
    'no_failed_jobs' => DB::table('failed_jobs')->count() === 0,
];
echo json_encode(['checks' => $checks, 'all_passed' => ! in_array(false, $checks, true)], JSON_THROW_ON_ERROR).PHP_EOL;
if (in_array(false, $checks, true)) {
    exit(1);
}
