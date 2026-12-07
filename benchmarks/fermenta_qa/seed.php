<?php

use App\Models\Company;
use App\Models\Person\Client;
use Illuminate\Support\Facades\DB;
use Tests\Feature\DomainTestHelpers;

/** Fixture independiente: ejecutar solo desde la copia QA autorizada mediante Artisan. */
final class FermentaQaFixture
{
    use DomainTestHelpers;

    /** @return array<string, int|string> */
    public function prepare(): array
    {
        if (! app()->environment('testing')
            || config('database.default') !== 'sqlite'
            || config('database.connections.sqlite.database') !== '/app/oe604-qa.sqlite') {
            throw new RuntimeException('La fixture requiere la base SQLite exclusiva de OE6.04.');
        }

        if (Company::query()->exists()) {
            throw new RuntimeException('La base QA debe estar nueva; no se sobrescriben datos existentes.');
        }

        $this->setUpDomainData();
        $this->testCompany->forceFill(['name' => 'Empresa QA ficticia OE604', 'slug' => 'oe604-qa'])->save();
        $this->testUser->forceFill([
            'username' => 'qa_operator',
            'email' => 'qa-operator@example.test',
            'password' => bin2hex(random_bytes(32)),
        ])->save();

        $first = $this->createProduct(['name' => 'Producto QA A', 'sku' => 'QA-ART-001', 'stock' => 100]);
        $second = $this->createProduct(['name' => 'Producto QA B', 'sku' => 'QA-ART-002', 'stock' => 50]);
        $this->generateSaleDetails([$first, $second], 10.00);
        $person = $this->createPerson([
            'first_name' => 'Cliente QA',
            'last_name' => 'Ficticio',
            'document_number' => '00000001',
        ]);
        Client::create(['person_id' => $person->id, 'is_active' => true]);

        return [
            'fixture_version' => 'oe604.fermenta.qa.v1',
            'companies' => 1,
            'technical_main_branches' => 1,
            'synthetic_users' => 1,
            'clients' => 1,
            'products' => 2,
            'orders' => 0,
            'sales' => 0,
            'initial_product_stock_total' => 150,
        ];
    }
}

echo json_encode(
    DB::transaction(fn () => (new FermentaQaFixture)->prepare()),
    JSON_THROW_ON_ERROR | JSON_UNESCAPED_UNICODE,
).PHP_EOL;
