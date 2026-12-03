<?php

namespace Tests\Unit;

use App\Data\ClassificationRunData;
use App\Services\ClassificationHistoryWriter;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Log;
use PDOException;
use Tests\TestCase;

class ClassificationHistoryWriterTest extends TestCase
{
    public function test_missing_database_directory_is_reported_without_sensitive_context(): void
    {
        $databasePath = sys_get_temp_dir().'/missing-'.bin2hex(random_bytes(8)).'/history.sqlite';
        $originalDatabase = config('database.connections.sqlite.database');

        config([
            'database.default' => 'sqlite',
            'database.connections.sqlite.database' => $databasePath,
            'database.connections.sqlite.journal_mode' => null,
        ]);
        DB::purge('sqlite');

        Log::shouldReceive('warning')
            ->once()
            ->with('Classification history persistence failed.', [
                'code' => 'classification_history_write_failed',
            ]);

        try {
            $this->assertFalse(app(ClassificationHistoryWriter::class)->record(
                ClassificationRunData::unavailable(12.5)
            ));
        } finally {
            DB::purge('sqlite');
            config(['database.connections.sqlite.database' => $originalDatabase]);
        }
    }

    public function test_unwritable_database_directory_does_not_break_the_writer(): void
    {
        $directory = sys_get_temp_dir().'/readonly-'.bin2hex(random_bytes(8));
        mkdir($directory, 0700);
        chmod($directory, 0500);

        $originalDatabase = config('database.connections.sqlite.database');
        config([
            'database.default' => 'sqlite',
            'database.connections.sqlite.database' => $directory.'/history.sqlite',
            'database.connections.sqlite.journal_mode' => null,
        ]);
        DB::purge('sqlite');

        Log::shouldReceive('warning')
            ->once()
            ->with('Classification history persistence failed.', [
                'code' => 'classification_history_write_failed',
            ]);

        try {
            $this->assertFalse(app(ClassificationHistoryWriter::class)->record(
                ClassificationRunData::failed(5.0)
            ));
        } finally {
            DB::purge('sqlite');
            config(['database.connections.sqlite.database' => $originalDatabase]);
            chmod($directory, 0700);
            @unlink($directory.'/history.sqlite');
            rmdir($directory);
        }
    }

    public function test_log_failure_also_does_not_escape_to_the_classification_response(): void
    {
        $databasePath = sys_get_temp_dir().'/missing-'.bin2hex(random_bytes(8)).'/history.sqlite';
        $originalDatabase = config('database.connections.sqlite.database');

        config([
            'database.default' => 'sqlite',
            'database.connections.sqlite.database' => $databasePath,
            'database.connections.sqlite.journal_mode' => null,
        ]);
        DB::purge('sqlite');

        Log::shouldReceive('warning')
            ->once()
            ->andThrow(new \RuntimeException('PRIVATE_LOG_MARKER'));

        try {
            $this->assertFalse(app(ClassificationHistoryWriter::class)->record(
                ClassificationRunData::unavailable(12.5)
            ));
        } finally {
            DB::purge('sqlite');
            config(['database.connections.sqlite.database' => $originalDatabase]);
        }
    }

    public function test_wal_allows_readers_and_busy_timeout_bounds_a_second_writer(): void
    {
        $databasePath = tempnam(sys_get_temp_dir(), 'history-lock-');
        $originalDatabase = config('database.connections.sqlite.database');

        config([
            'database.default' => 'sqlite',
            'database.connections.sqlite.database' => $databasePath,
            'database.connections.sqlite.busy_timeout' => 300,
            'database.connections.sqlite.journal_mode' => 'WAL',
        ]);
        DB::purge('sqlite');

        $writer = new \PDO('sqlite:'.$databasePath);
        $writer->exec('PRAGMA journal_mode = WAL');
        $writer->exec('CREATE TABLE lock_probe (id INTEGER PRIMARY KEY)');
        $writer->exec('BEGIN IMMEDIATE');

        try {
            $connection = DB::connection('sqlite');
            $this->assertSame('wal', strtolower((string) $connection->selectOne('PRAGMA journal_mode')->journal_mode));
            $this->assertSame(300, (int) $connection->selectOne('PRAGMA busy_timeout')->timeout);
            $this->assertSame(0, (int) $connection->table('lock_probe')->count());

            $startedAt = hrtime(true);
            try {
                $connection->table('lock_probe')->insert(['id' => 1]);
                $this->fail('A concurrent writer should wait for the configured timeout.');
            } catch (PDOException) {
                $elapsedMs = (hrtime(true) - $startedAt) / 1_000_000;
                $this->assertGreaterThanOrEqual(250, $elapsedMs);
                $this->assertLessThan(3000, $elapsedMs);
            }

            $writer->exec('COMMIT');
            $connection->table('lock_probe')->insert(['id' => 1]);
            $this->assertSame(1, (int) $connection->table('lock_probe')->count());
        } finally {
            if ($writer->inTransaction()) {
                $writer->exec('ROLLBACK');
            }

            DB::purge('sqlite');
            config(['database.connections.sqlite.database' => $originalDatabase]);
            unset($writer);
            @unlink($databasePath);
            @unlink($databasePath.'-shm');
            @unlink($databasePath.'-wal');
        }
    }
}
