<?php

use App\Models\Branch;
use App\Models\Company;
use App\Models\Person\Client;
use App\Models\Person\Employee;
use App\Models\Products\BakeryProduct;
use Illuminate\Support\Facades\DB;
use Spatie\Permission\Models\Permission;
use Tests\Feature\DomainTestHelpers;

/** Reutiliza la receta ficticia en MySQL QA; no modifica código empresarial. */
final class FermentaHttpQaFixture
{
    use DomainTestHelpers;

    public function prepare(): array
    {
        if (! app()->environment('qa') || config('database.default') !== 'mysql'
            || config('database.connections.mysql.database') !== 'oe604_fermenta_qa'
            || Company::query()->exists() || strlen((string) getenv('QA_HTTP_PASSWORD')) < 32) {
            throw new RuntimeException('Solo se admite MySQL QA vacío y autorizado.');
        }
        $this->setUpDomainData();
        $this->testCompany->forceFill(['name' => 'Empresa QA ficticia OE604', 'slug' => 'oe604-qa'])->save();
        $this->testUser->forceFill([
            'username' => 'qa_operator', 'email' => 'qa-operator@example.test',
            'password' => (string) getenv('QA_HTTP_PASSWORD'),
            'branch_id' => Branch::query()->where('code', Branch::MAIN_CODE)->value('id'),
        ])->save();
        foreach (['listar productos', 'editar productos', 'listar clientes', 'editar clientes',
            'listar pedidos', 'crear pedidos', 'crear ventas', 'listar ventas',
            'ajustar stock productos', 'ver cuentas por cobrar'] as $permission) {
            Permission::query()->firstOrCreate(['name' => $permission, 'guard_name' => 'web']);
            $this->testUser->givePermissionTo($permission);
        }
        Employee::factory()->create([
            'person_id' => $this->testUser->person_id, 'branch_id' => $this->testUser->branch_id,
            'start_date' => '2026-01-01', 'salary' => 50,
        ]);
        $first = $this->createProduct(['name' => 'Producto QA A', 'sku' => 'QA-ART-001', 'stock' => 100]);
        $second = $this->createProduct(['name' => 'Producto QA B', 'sku' => 'QA-ART-002', 'stock' => 50]);
        $this->generateSaleDetails([$first, $second], 10.00);
        $supplier = $this->createSupplier(['person' => [
            'first_name' => 'Proveedor QA', 'last_name' => 'Ficticio', 'document_number' => '00000002',
        ]]);
        foreach ([$first, $second] as $product) {
            $product->purchaseSale()->update(['supplier_id' => $supplier->id]);
        }
        $person = $this->createPerson(['first_name' => 'Cliente QA', 'last_name' => 'Ficticio', 'document_number' => '00000001']);
        $client = Client::create(['person_id' => $person->id, 'is_active' => true]);
        $bakery = BakeryProduct::factory()->create(['selling_price' => 10]);
        $this->createOpenRegister();

        return ['company_id' => $this->testCompany->id, 'product_id' => $first->id,
            'client_id' => $client->id, 'bakery_product_id' => $bakery->id];
    }
}

echo json_encode(DB::transaction(fn () => (new FermentaHttpQaFixture)->prepare()), JSON_THROW_ON_ERROR).PHP_EOL;
