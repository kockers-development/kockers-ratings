<?php

namespace Database\Seeders;

use App\Models\User;
use App\Models\Category;
use App\Models\Subcategory;
// use Illuminate\Database\Console\Seeds\WithoutModelEvents;
use Illuminate\Database\Seeder;

class DatabaseSeeder extends Seeder
{
    /**
     * Seed the application's database.
     */
    public function run(): void
    {
        $films = Category::create([
            'name' => 'Films',
        ]);

        Subcategory::create([
            'name' => 'Horror',
            'category_id' => $films->id,
        ]);

        Subcategory::create([
            'name' => 'Thriller',
            'category_id' => $films->id,
        ]);

        Subcategory::create([
            'name' => 'Drama',
            'category_id' => $films->id,
        ]);

        Subcategory::create([
            'name' => 'Comedy',
            'category_id' => $films->id,
        ]);

        Subcategory::create([
            'name' => 'Fantasy',
            'category_id' => $films->id,
        ]);

        Subcategory::create([
            'name' => 'Action',
            'category_id' => $films->id,
        ]);

        $music = Category::create([
            'name' => 'Music',
        ]);

        Subcategory::create([
            'name' => 'Rock',
            'category_id' => $music->id,
        ]);

        Subcategory::create([
            'name' => 'Hip-hop',
            'category_id' => $music->id,
        ]);

        Subcategory::create([
            'name' => 'R&B',
            'category_id' => $music->id,
        ]);

        Subcategory::create([
            'name' => 'EDM',
            'category_id' => $music->id,
        ]);

        Subcategory::create([
            'name' => 'Pop',
            'category_id' => $music->id,
        ]);

        Subcategory::create([
            'name' => 'Reggae',
            'category_id' => $music->id,
        ]);

        Subcategory::create([
            'name' => 'Chanson',
            'category_id' => $music->id,
        ]);

        Subcategory::create([
            'name' => 'Mixed',
            'category_id' => $music->id,
        ]);

        $anime = Category::create([
            'name' => 'Anime',
        ]);

        Subcategory::create([
            'name' => 'Romance',
            'category_id' => $anime->id,
        ]);

        Subcategory::create([
            'name' => 'Fantasy',
            'category_id' => $anime->id,
        ]);

        Subcategory::create([
            'name' => 'Action',
            'category_id' => $anime->id,
        ]);

        Subcategory::create([
            'name' => 'Drama',
            'category_id' => $anime->id,
        ]);

        Subcategory::create([
            'name' => 'Horror',
            'category_id' => $anime->id,
        ]);

        Subcategory::create([
            'name' => 'Mystery',
            'category_id' => $anime->id,
        ]);

        Subcategory::create([
            'name' => 'Comedy',
            'category_id' => $anime->id,
        ]);

        Subcategory::create([
            'name' => 'Isekai',
            'category_id' => $anime->id,
        ]);

        $cartoons = Category::create([
            'name' => 'Cartoon',
        ]);

        Subcategory::create([
            'name' => 'Comedy',
            'category_id' => $cartoons->id,
        ]);

        Subcategory::create([
            'name' => 'Drama',
            'category_id' => $cartoons->id,
        ]);

        Subcategory::create([
            'name' => 'Adventure',
            'category_id' => $cartoons->id,
        ]);

        Subcategory::create([
            'name' => 'Fantasy',
            'category_id' => $cartoons->id,
        ]);

        Subcategory::create([
            'name' => 'Horror',
            'category_id' => $cartoons->id,
        ]);

        Subcategory::create([
            'name' => 'Science',
            'category_id' => $cartoons->id,
        ]);

        Subcategory::create([
            'name' => 'Action',
            'category_id' => $cartoons->id,
        ]);

        Subcategory::create([
            'name' => 'Musical',
            'category_id' => $cartoons->id,
        ]);

        Subcategory::create([
            'name' => 'Childrens',
            'category_id' => $cartoons->id,
        ]);
    }
}
