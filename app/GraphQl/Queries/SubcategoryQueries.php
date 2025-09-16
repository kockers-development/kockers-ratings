<?php
namespace App\GraphQl\Queries;

use App\Models\Subcategory;
class SubcategoryQueries {
    public function getSubcategory($_, array $args) {
        return Subcategory::all();
    }
}
