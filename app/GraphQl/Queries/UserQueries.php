<?php

namespace App\GraphQl\Queries;

use App\Models\User;
use Illuminate\Support\Facades\Auth;
use Illuminate\Support\Facades\Redis;

class UserQueries {
    public function me() {
        return Auth::user();
    }
}
