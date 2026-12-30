Shader "Halewater/Personnage"
{
    Properties
    {
        [NoScaleOffset] _BaseMap ("Couleur", 2D) = "white" {}
        [NoScaleOffset] _Normale ("Normale", 2D) = "bump" {}
        [NoScaleOffset] _Masque ("Occlusion, rugosite, metal", 2D) = "white" {}
        [NoScaleOffset] _Etoffe ("Normale du tissu, hors visage", 2D) = "bump" {}
        _Relief ("Force de la normale", Range(0,3)) = 1
        _Grain ("Force du tissu", Range(0,1)) = 0
        _Rugosite ("Rugosite (multiplie)", Range(0,2)) = 1
        _Metal ("Metal", Range(0,1)) = 0
        _Lisere ("Lumiere a contre-jour", Range(0,3)) = .5
        _Uni ("Couleur prise aux sommets", Range(0,1)) = 0
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        HLSLINCLUDE
        #include "Halewater.hlsl"
        TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap); TEXTURE2D(_Normale); TEXTURE2D(_Masque); TEXTURE2D(_Etoffe); SAMPLER(sampler_Etoffe);
        CBUFFER_START(UnityPerMaterial)
        half4 _Cuit, _CielSoleil; half _Relief, _Grain, _Rugosite, _Metal, _Lisere, _Uni;
        CBUFFER_END
        ENDHLSL
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex V
            #pragma fragment F
            #pragma multi_compile_fragment _ _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            struct A { float4 p : POSITION; half3 n : NORMAL; float2 uv : TEXCOORD0; half4 c : COLOR; float3 repos : TEXCOORD2; };
            struct I { float4 p : SV_POSITION; float3 ws : TEXCOORD0; half3 n : TEXCOORD1; float2 uv : TEXCOORD2; half4 c : TEXCOORD3; float3 repos : TEXCOORD4; };
            I V(A i) { I o; o.ws = TransformObjectToWorld(i.p.xyz); o.n = TransformObjectToWorldNormal(i.n); o.p = TransformWorldToHClip(o.ws); o.uv = i.uv; o.c = i.c; o.repos = i.repos; return o; }
            float Hache(float3 p) { p = frac(p * .3183099 + .1); p *= 17; return frac(p.x * p.y * p.z * (p.x + p.y + p.z)); }
            // Bruit de valeur et sa pente : xyz la pente, w la valeur.
            float4 Bruit(float3 x)
            {
                float3 p = floor(x), w = frac(x), u = w * w * (3 - 2 * w), du = 6 * w * (1 - w);
                float a = Hache(p), b = Hache(p + float3(1, 0, 0)), c = Hache(p + float3(0, 1, 0)), d = Hache(p + float3(1, 1, 0)), e = Hache(p + float3(0, 0, 1)), f = Hache(p + float3(1, 0, 1)), g = Hache(p + float3(0, 1, 1)), h = Hache(p + 1);
                float k1 = b - a, k2 = c - a, k3 = e - a, k4 = a - b - c + d, k5 = a - c - e + g, k6 = a - b - e + f, k7 = -a + b + c - d + e - f - g + h;
                return float4(du * float3(k1 + k4 * u.y + k6 * u.z + k7 * u.y * u.z, k2 + k5 * u.z + k4 * u.x + k7 * u.z * u.x, k3 + k6 * u.x + k5 * u.y + k7 * u.x * u.y), a + k1 * u.x + k2 * u.y + k3 * u.z + k4 * u.x * u.y + k5 * u.y * u.z + k6 * u.z * u.x + k7 * u.x * u.y * u.z);
            }
            half4 F(I i) : SV_Target
            {
                Matiere m; m.ng = normalize(i.n); half3 alb = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).rgb; half3 a = SAMPLE_TEXTURE2D(_Masque, sampler_BaseMap, i.uv).rgb;
                alb = lerp(alb, i.c.rgb * i.c.rgb, _Uni); half3 t = UnpackNormalScale(SAMPLE_TEXTURE2D(_Normale, sampler_BaseMap, i.uv), _Relief);
                m.n = _Uni > .5h ? m.ng : NormaleDetail(m.ng, t, i.ws, i.uv); half trame = _Grain * i.c.a * (1 - .7h * _HPeint), photo = 1 - _HPeint; // le grain de peau et la fibre, photographiques, s'effacent dans le rendu peint
                if (trame > .01h)
                {
                    // Trame du tissu posee sur le corps au repos : elle suit les plis sans glisser.
                    float2 q = float2(i.repos.x * (abs(m.ng.x) > .7 ? 0 : 1) + i.repos.z, i.repos.y) * 5.5; half3 e = UnpackNormalScale(SAMPLE_TEXTURE2D(_Etoffe, sampler_Etoffe, q), trame);
                    m.n = normalize(m.n + (NormaleDetail(m.ng, e, i.ws, q) - m.ng)); alb *= 1 - trame * .22h * saturate(length(e.xy) * 1.6h);
                }
                half tissu = i.c.a * (1 - _Uni), nu = (1 - i.c.a) * (1 - _Uni), chair = 0, rug = a.g * _Rugosite;
                float pas = length(fwidth(i.repos));
                if (nu > .5h)
                {
                    // Pores et grain de la peau, effaces des qu'ils passent sous le pixel.
                    chair = saturate((alb.r - alb.b) * 5 - .25h) * saturate((alb.g / max(alb.r, .01h) - .42h) * 6) * (1 - a.b);
                    half pres = saturate(1.5 - pas * 700) * photo, moyen = saturate(1.5 - pas * 190) * photo; float4 fin = 0, large = 0;
                    UNITY_BRANCH if (moyen > .01h) { large = Bruit(i.repos * 210); UNITY_BRANCH if (pres > .01h) fin = Bruit(i.repos * 760); }
                    half3 pente = (half3)(large.xyz * .055 * moyen + fin.xyz * .075 * pres); m.n = normalize(m.n - (pente - m.ng * dot(pente, m.ng)));
                    rug *= 1 + ((half)large.w - .5h) * .22h * moyen + ((half)fin.w - .5h) * .2h * pres;
                    // Rougeurs diffuses sous la peau.
                    half sang = (half)Bruit(i.repos * 26).w - .5h; alb *= 1 + chair * sang * half3(.10h, -.05h, -.05h);
                }
                else
                {
                    // Usure du tissu : zones passees, bas poussiereux, fibre fine vue de pres.
                    half use = (half)(Bruit(i.repos * 7).w * .6 + Bruit(i.repos * 19).w * .4), bas = saturate(1 - (half)i.repos.y * 2.6h);
                    alb *= lerp(.84h, 1.1h, use); alb = lerp(alb, half3(.13h, .1h, .075h), bas * bas * (.35h + .4h * use));
                    half pres = saturate(1.5 - pas * 330) * photo; UNITY_BRANCH if (pres > .01h) { half3 pente = (half3)Bruit(i.repos * float3(520, 170, 520)).xyz * .09h * pres; m.n = normalize(m.n - (pente - m.ng * dot(pente, m.ng))); }
                    rug = max(rug, lerp(.72h, .9h, use) * tissu);
                }
                m.alb = max(alb, .004h); m.rug = clamp(rug, .06h, 1); m.metal = _Metal * a.b; m.ao = a.r; m.lisere = _Lisere * (1 + .7h * tissu);
                // La lumiere du sol voisin, un peu moins forte sur ce qui regarde vers le bas.
                half haut = .74h + .26h * m.n.y; half4 cuit = _Cuit; cuit.rgb *= haut;
                half3 col = Eclaire(m, i.ws, cuit, _CielSoleil.x, _CielSoleil.y);
                // Lumiere qui traverse la peau : l'ombre rougit au bord au lieu de griser.
                half face = saturate(dot(m.ng, normalize(_WorldSpaceCameraPos - i.ws))); Light l = GetMainLight(); half passe = saturate(dot(m.ng, l.direction) * .6h + .4h) - saturate(dot(m.ng, l.direction));
                col += chair * m.alb * half3(1, .26h, .13h) * (cuit.rgb * (1 - face) * .3h + l.color * passe * _CielSoleil.y * .5h) * m.ao;
                // Lumiere de portrait : une source large en haut a droite de l'oeil, un contre-jour froid de l'autre cote.
                half3 vue = normalize(_WorldSpaceCameraPos - i.ws), cote = normalize(cross(vue, half3(0, 1, 0)));
                half3 lieu = cuit.rgb * _HJour.rgb + _HLampes.rgb * (_HLampes.w * Lueurs(cuit.a)); half force = Lum(lieu); lieu = lerp(1, lieu / max(force, .02h), .6h);
                half large = saturate(dot(m.n, normalize(vue * .5h + half3(0, .62h, 0) - cote * .62h)) * .62h + .38h); large *= large;
                half bord = pow(1 - saturate(dot(m.n, vue)), 3) * saturate(dot(m.n, normalize(cote + half3(0, .5h, 0))) * .8h + .2h);
                col += m.alb * (1 - m.metal) * m.ao * lieu * (large * (.18h + .95h * saturate(.42h - force)) * _HPeint);
                col += half3(.42, .6, 1) * (m.alb + .03h) * (bord * m.ao * (.35h + .4h * force) * _HPeint);
                return half4(Brume(col, i.ws), 1);
            }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="ShadowCaster" }
            ColorMask 0
            HLSLPROGRAM
            #pragma vertex V
            #pragma fragment F
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
            float3 _LightDirection;
            struct A { float4 p : POSITION; half3 n : NORMAL; };
            float4 V(A i) : SV_POSITION { return ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(TransformObjectToWorld(i.p.xyz), TransformObjectToWorldNormal(i.n), _LightDirection))); }
            half4 F() : SV_Target { return 0; }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="DepthOnly" }
            ColorMask R
            HLSLPROGRAM
            #pragma vertex V
            #pragma fragment F
            float4 V(float4 p : POSITION) : SV_POSITION { return TransformWorldToHClip(TransformObjectToWorld(p.xyz)); }
            half F(float4 p : SV_POSITION) : SV_Target { return p.z; }
            ENDHLSL
        }
    }
}
