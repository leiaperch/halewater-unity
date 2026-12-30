Shader "Halewater/Decor"
{
    Properties
    {
        _BaseMap ("Couleur", 2D) = "white" {}
        [NoScaleOffset] _Normale ("Normale", 2D) = "bump" {}
        [NoScaleOffset] _Masque ("Occlusion, rugosite, metal", 2D) = "white" {}
        _Teinte ("Teinte d'une piece", Vector) = (1,1,1,1)
        _Teinte2 ("Teinte de l'autre bout de la nuance", Vector) = (1,1,1,1)
        _Gris ("Desaturation", Range(0,1)) = 0
        _Contraste ("Contraste de la photo", Range(0,2)) = 1
        _Relief ("Force de la normale", Range(0,3)) = 1
        _Rugosite ("Rugosite (multiplie)", Range(0,2)) = 1
        _Metal ("Metal", Range(0,1)) = 0
        _Franc ("Metal nu, sans les taches de la photo", Range(0,1)) = 0
        _Grain ("Grain fin, pores et mouchetures", Range(0,1)) = 0
        _Maille ("Finesse du grain", Range(.5,12)) = 1
        _Fil ("Sens du grain : 1 en long, -1 en travers", Range(-1,1)) = 0
        _Lisere ("Lumiere a contre-jour", Range(0,3)) = 0
        _Eau ("Eau que garde la surface apres la pluie", Range(0,1)) = .3
        _Crue ("Trace de la crue au bas des murs", Range(0,1)) = 0
        _Mousse ("Mousse et depots, lus dans le bleu des sommets", Range(0,1)) = 0
        _Suie ("Suie, lue dans le bleu des sommets", Range(0,1)) = 0
        _Macro ("Grandes taches", Range(0,1)) = .3
        _Vent ("Prise au vent, en metres", Range(0,.05)) = 0
        [Enum(UnityEngine.Rendering.CullMode)] _Face ("Faces cachees", Float) = 2
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        HLSLINCLUDE
        #include "Halewater.hlsl"
        TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap); TEXTURE2D(_Normale); TEXTURE2D(_Masque);
        CBUFFER_START(UnityPerMaterial)
        float4 _BaseMap_ST; half4 _Teinte, _Teinte2; half _Gris, _Contraste, _Relief, _Rugosite, _Metal, _Franc, _Grain, _Maille, _Fil, _Lisere, _Eau, _Crue, _Mousse, _Macro, _Vent, _Suie, _Face;
        CBUFFER_END
        float3 Place(float3 p) { float3 w = TransformObjectToWorld(p); if (_Vent > 0) w += _Vent * float3(sin(_Time.y * 1.7 + w.x * 3 + w.y * 5), .3 * sin(_Time.y * 2.3 + w.z * 7), cos(_Time.y * 1.3 + w.z * 4 + w.y * 3)); return w; }
        ENDHLSL
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            Cull [_Face]
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex V
            #pragma fragment F
            #pragma multi_compile_fragment _ _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            struct A { float4 p : POSITION; half3 n : NORMAL; float2 uv : TEXCOORD0; half4 c : COLOR; half4 l : TEXCOORD1; };
            struct I { float4 p : SV_POSITION; float3 ws : TEXCOORD0; half3 n : TEXCOORD1; float2 uv : TEXCOORD2; half4 c : TEXCOORD3; half4 l : TEXCOORD4; };
            I V(A i) { I o; o.ws = Place(i.p.xyz); o.n = TransformObjectToWorldNormal(i.n); o.p = TransformWorldToHClip(o.ws); o.uv = TRANSFORM_TEX(i.uv, _BaseMap); o.c = i.c; o.l = i.l; return o; }
            half4 F(I i, bool devant : SV_IsFrontFace) : SV_Target
            {
                Matiere m; m.ng = normalize(i.n) * (devant ? 1 : -1); half3 alb = SAMPLE_TEXTURE2D_BIAS(_BaseMap, sampler_BaseMap, i.uv, 1.4h * _HPeint).rgb; half3 a = SAMPLE_TEXTURE2D(_Masque, sampler_BaseMap, i.uv).rgb;
                half3 t = UnpackNormalScale(SAMPLE_TEXTURE2D(_Normale, sampler_BaseMap, i.uv), _Relief);
                half gr = 0, pique = 0;
                if (_Grain > 0)
                {
                    float2 e = float2(1 + .9 * min(_Fil, 0), 1 - .9 * max(_Fil, 0)); float2 u1 = i.uv * (2.3 * _Maille) * e, u2 = i.uv * (7.1 * _Maille) * e + .37; half s1 = SAMPLE_TEXTURE2D(_HBruit, sampler_HBruit, u1).r, s2 = SAMPLE_TEXTURE2D(_HBruit, sampler_HBruit, u2).r;
                    half2 pente = half2(SAMPLE_TEXTURE2D(_HBruit, sampler_HBruit, u2 + float2(.012, 0)).r, SAMPLE_TEXTURE2D(_HBruit, sampler_HBruit, u2 + float2(0, .012)).r) - s2; t.xy -= pente * (_Grain * 3.2h);
                    gr = ((s1 - .52h) * 1.5h + (s2 - .52h) * 1.9h) * _Grain; pique = smoothstep(.66h, .78h, SAMPLE_TEXTURE2D(_HBruit, sampler_HBruit, i.uv * (9.7 * _Maille) + .71).r) * _Grain;
                }
                m.n = NormaleDetail(m.ng, normalize(t), i.ws, i.uv);
                half g = Lum(alb); alb = lerp(alb, g, _Gris); alb = max(lerp(.18h, alb, _Contraste), .004h) * lerp(_Teinte.rgb, _Teinte2.rgb, saturate(i.c.g + gr * .35h)) * max(.25h, 1 + gr * .9h - pique * .45h);
                // Peinture : couleur plus franche, creux tires vers un brun violet, dessus des reliefs eclaircis.
                half vif = Lum(alb); alb = max(lerp(vif, alb, 1 + .1h * _HPeint), .003h) * lerp(1, lerp(half3(.5, .45, .56), half3(1.14, 1.12, 1.08), smoothstep(.3h, .95h, a.r)), _HPeint);
                float2 plan = abs(m.ng.y) > .6 ? i.ws.xz : float2(i.ws.x + i.ws.z, i.ws.y); half b1 = SAMPLE_TEXTURE2D(_HBruit, sampler_HBruit, plan * .11).r, b2 = SAMPLE_TEXTURE2D(_HBruit, sampler_HBruit, plan * .53 + .37).r; half tache = b1 * .65h + b2 * .35h;
                alb *= lerp(1, .55h + .9h * tache, _Macro); m.rug = saturate(a.g * _Rugosite * (1 - gr * .5h)); m.metal = _Metal * lerp(a.b, 1, _Franc); m.ao = a.r; m.lisere = _Lisere;
                if (_Mousse > 0) { half k = smoothstep(.42h, .8h, i.c.b + (tache - .5h) * .9h + (.6h - a.r) * .3h) * _Mousse; alb = lerp(alb, half3(.075, .085, .028) * (.6h + g * 2.2h), k); m.rug = lerp(m.rug, .95h, k); }
                if (_Suie > 0) { half k = smoothstep(.12h, .95h, i.c.b * 1.05h + (tache - .5h) * .55h * saturate(i.c.b * 3) + (.6h - a.r) * .25h * i.c.b) * _Suie; alb = lerp(alb, half3(.019, .0165, .0145) * (.6h + g * 1.6h), k * .93h); m.rug = lerp(m.rug, .92h, k * .8h); m.metal *= 1 - k; }
                if (_Crue > 0)
                {
                    half haut = .86h + (b1 - .5h) * .5h + (b2 - .5h) * .14h, sous = smoothstep(haut + .03h, haut - .1h, i.ws.y), ligne = smoothstep(.05h, 0, abs(i.ws.y - haut + .02h)) * smoothstep(.35h, .6h, b2);
                    half coule = smoothstep(haut + .5h, haut, i.ws.y) * (1 - sous) * .35h; alb = lerp(alb, alb * half3(.5, .43, .34), (sous * (.55h + .45h * tache) + coule) * _Crue); alb = lerp(alb, half3(.21, .175, .13), ligne * _Crue * .45h);
                    half pied = smoothstep(.32h, 0, i.ws.y + (b2 - .5h) * .3h); alb = lerp(alb, alb * half3(.42, .42, .33), pied * _Crue);
                }
                // Un corps mouille fonce, et l'eau qui stagne l'aplanit.
                half dehors = smoothstep(.015h, .12h, i.c.r) * _HJour.w, film = _Eau * dehors * lerp(.35h, 1, saturate(m.ng.y)); half creux = saturate(film * (1.25h + (b2 - .5h) * 1.6h + (.55h - a.r) * .8h));
                alb *= 1 - .48h * saturate(film * 1.3h); m.rug = lerp(m.rug, .13h + .14h * a.g, creux); m.n = normalize(lerp(m.n, m.ng, creux * .55h)); m.alb = alb;
                return half4(Brume(Eclaire(m, i.ws, i.l, i.c.r, i.c.a), i.ws), 1);
            }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="ShadowCaster" }
            ColorMask 0 Cull [_Face]
            HLSLPROGRAM
            #pragma vertex V
            #pragma fragment F
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
            float3 _LightDirection;
            struct A { float4 p : POSITION; half3 n : NORMAL; };
            float4 V(A i) : SV_POSITION { return ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(Place(i.p.xyz), TransformObjectToWorldNormal(i.n), _LightDirection))); }
            half4 F() : SV_Target { return 0; }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="DepthOnly" }
            ColorMask R Cull [_Face]
            HLSLPROGRAM
            #pragma vertex V
            #pragma fragment F
            float4 V(float4 p : POSITION) : SV_POSITION { return TransformWorldToHClip(Place(p.xyz)); }
            half F(float4 p : SV_POSITION) : SV_Target { return p.z; }
            ENDHLSL
        }
    }
}
