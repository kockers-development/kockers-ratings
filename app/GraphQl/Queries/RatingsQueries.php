<?php
namespace App\GraphQl\Queries;

use App\Models\Rating;
use Illuminate\Support\Facades\Auth;

class RatingsQueries {
    public function getRatings($_, array $args) {
        return Rating::where(['item_id' => $args['item_id']])->get();
    }

    public function getAlreadyRated($_, array $args) {
        $user = Auth::user();
        if (!$user) {
            return false;
        }
        return Rating::where(['user_id' => $user->id, 'item_id' => $args['item_id']])->exists();
    }



}
