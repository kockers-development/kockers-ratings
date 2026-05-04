<?php
namespace App\GraphQl\Mutations;

use App\Models\Rating;
use Illuminate\Support\Facades\Auth;

class RatingsMutator {
    public function addRating($_, array $args) {
        try{
            $user = Auth::user();
            $ratings = Rating::create([
                'user_id' => $user->id,
                'item_id' => $args['item_id'],
                'description' => $args['description'],
                'idea' => $args['idea'],
                'quality' => $args['quality'],
                'emotion' => $args['emotion'],
                'structure' => $args['structure'],
                'meaning' => $args['meaning'],
                're_experience' => $args['re_experience'],
                'impression' => $args['impression'],
                'result' => $args['result'],
                ]);
            return $ratings;
        } catch(\Exception $e) {
            throw new \Exception($e);
        }
    }
    public function deleteRatings($_, array $args) {

    }
}
