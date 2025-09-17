<?php
namespace App\GraphQl\Queries;

use App\Models\Subcategory;
class SubcategoryQueries {
    public function getSubcategory($_, array $args) {
        return Subcategory::where(['category_id' => $args['category_id']])->get();
    }
}
