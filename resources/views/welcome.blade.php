<!doctype html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport"
          content="width=device-width, user-scalable=no, initial-scale=1.0, maximum-scale=1.0, minimum-scale=1.0">
    <meta http-equiv="X-UA-Compatible" content="ie=edge">
    <link rel="shortcut icon" href="{{Vite::asset('resources/img/logo.svg')}}" type="image/x-icon">
    @vite(['resources/css/app.css', 'resources/js/app.js'])
    <title>Kockers Rating</title>
</head>
<body class="bg-[#FFFBFB] overflow-x-hidden">
    <div id="app"></div>

    <script type="module" src="{{ Vite::asset('resources/js/app/js') }}"></script>
</body>
</html>
