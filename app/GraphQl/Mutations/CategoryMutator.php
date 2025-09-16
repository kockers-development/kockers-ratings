<?php
namespace App\GraphQl\Mutations;

use App\Models\Category;

class CategoryMutator {
    public function addCategory ($_, array $args) {
        try {
            $category = Category::create(['name' => $args['name']]);
            return $category;
        } catch(\Exception $e) {
            throw new \Exception("Ошибка при создании категории");
        }
    }

    public function deleteCategory ($_, array $args) {
        try {
            return Category::where('id', $args['id'])->delete() > 0;
        } catch(\Exception $e) {
            throw new \Exception("Категория не найдена");
        }
    }
}
