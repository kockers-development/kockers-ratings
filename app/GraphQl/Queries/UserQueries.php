<?php

namespace App\GraphQl\Queries;

use Illuminate\Support\Facades\Auth;

class UserQueries {
    public function me() {
        return Auth::user();
    }
}
