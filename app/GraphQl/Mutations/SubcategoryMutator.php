<?php
namespace App\GraphQl\Mutations;

use App\Models\Subcategory;

class SubcategoryMutator {
    public function addSubcategory ($_, array $args) {
        try {
            $subcategory = Subcategory::create(['name' => $args['name'], "category_id" => $args['category_id']]);
            return $subcategory;
        } catch(\Exception $e) {
            throw new \Exception("Ошибка при создании подкатегории");
        }
    }

    public function deleteSubcategory ($_, array $args) {
        try {
            return Subcategory::where('id', $args['id'])->delete() > 0;
        } catch(\Exception $e) {
            throw new \Exception("Подкатегория не найдена");
        }
    }
}
