<?php
namespace App\GraphQl\Queries;

use App\Models\Category;
class CategoryQueries {
    public function getCategory($_, array $args) {
        return Category::all();
    }
}
