<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    /**
     * Run the migrations.
     */
    public function up(): void
    {
        Schema::create('ratings', function (Blueprint $table) {
            $table->uuid('id')->primary();
            $table->foreignUuId('user_id')->constrained('users');
            $table->foreignUuid('item_id')->constrained('items');
            $table->text('description')->nullable();
            $table->integer('idea');
            $table->integer('quality');
            $table->integer('emotion');
            $table->integer('structure');
            $table->integer('meaning');
            $table->integer('re_experience');
            $table->integer('impression');
            $table->float('result');
            $table->enum('pin',['dirt','bronze','silver','gold','platinum','diamond'])->default('dirt');
            $table->enum('status', ['approved', 'moderate', 'reject'])->default('moderate');
        });
    }

    /**
     * Reverse the migrations.
     */
    public function down(): void
    {
        Schema::dropIfExists('ratings');
    }
};
