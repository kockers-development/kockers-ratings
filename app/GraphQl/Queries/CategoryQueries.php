<?php
namespace App\GraphQl\Queries;

use App\Models\Category;
class CategoryQueries {
    public function getCategory() {
        return Category::all();
    }
    public function getPopularCategory() {
        return Category::latest()->take(3)->get();
    }
}
