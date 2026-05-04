<!doctype html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport"
          content="width=device-width, user-scalable=no, initial-scale=1.0, maximum-scale=1.0, minimum-scale=1.0">
    <meta http-equiv="X-UA-Compatible" content="ie=edge">
    <link rel="shortcut icon" href="{{asset('/img/logo.svg')}}" type="image/x-icon">
    @vite(['resources/css/app.css', 'resources/js/app.js'])
    <title>Kockers Rating</title>
</head>
<body class="bg-[#FFFBFB] overflow-x-hidden">
    <div id="app"></div>
    <svg xmlns="http://www.w3.org/2000/svg"
         aria-hidden="true"
         focusable="false"
         style="position: absolute; width: 0; height: 0; overflow: visible; pointer-events: none;">
        <filter
            id="glass-distortion"
            x="-50%" y="-50%" width="200%" height="200%"
            filterUnits="objectBoundingBox"
        >
            <feTurbulence
                type="fractalNoise"
                baseFrequency="0.01 0.01"
                numOctaves="1"
                seed="5"
                result="turbulence"
            />
            <feComponentTransfer in="turbulence" result="mapped">
                <feFuncR type="gamma" amplitude="1" exponent="10" offset="0.5" />
                <feFuncG type="gamma" amplitude="0" exponent="1" offset="0" />
                <feFuncB type="gamma" amplitude="0" exponent="1" offset="0.5" />
            </feComponentTransfer>
            <feGaussianBlur in="turbulence" stdDeviation="3" result="softMap" />
            <feSpecularLighting
                in="softMap"
                surfaceScale="5"
                specularConstant="1"
                specularExponent="100"
                lighting-color="white"
                result="specLight"
            >
                <fePointLight x="-200" y="-200" z="300" />
            </feSpecularLighting>
            <feComposite in="specLight" operator="arithmetic" k1="0" k2="1" k3="1" k4="0" result="litImage" />
            <feDisplacementMap in="SourceGraphic" in2="softMap" scale="150" xChannelSelector="R" yChannelSelector="G" />
        </filter>
    </svg>
    <script>
        function createSmoothFilterAnimation() {
            const turbulence = document.querySelector('#glass-distortion feTurbulence');
            const displacement = document.querySelector('#glass-distortion feDisplacementMap');
            const pointLight = document.querySelector('#glass-distortion fePointLight');

            let time = 0;

            function animate() {
                time += 0.1;

                const freq = 0.008 + Math.sin(time * 0.05) * 0.004;

                const scale = 120 + Math.sin(time * 0.02) * 300;

                const octaves = 1 + Math.sin(time * 0.01) * 0.5;

                const lightX = -200 + Math.sin(time * 0.03) * 50;
                const lightY = -200 + Math.cos(time * 0.025) * 40;
                const lightZ = 300 + Math.sin(time * 0.015) * 20;

                turbulence.setAttribute('baseFrequency', `${freq} ${freq}`);
                turbulence.setAttribute('numOctaves', Math.max(1, Math.round(octaves)));
                displacement.setAttribute('scale', Math.round(scale));
                pointLight.setAttribute('x', lightX);
                pointLight.setAttribute('y', lightY);
                pointLight.setAttribute('z', lightZ);

                requestAnimationFrame(animate);
            }

            animate();
        }

        document.addEventListener('DOMContentLoaded', createSmoothFilterAnimation);
    </script>
</body>
</html>
