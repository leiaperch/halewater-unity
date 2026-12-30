Shader "Hidden/Halewater/Peinture"
{
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" }
        ZTest Always ZWrite Off Cull Off
        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"
        half3 Oeil(float2 uv) { return sqrt(saturate(SAMPLE_TEXTURE2D_X_LOD(_BlitTexture, sampler_LinearClamp, uv, 0).rgb)); }
        ENDHLSL

        // Sens de la touche : tenseur de structure de l'image, a demi-taille.
        Pass
        {
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment F
            half L(float2 uv, float x, float y) { return dot(Oeil(uv + float2(x, y) * _BlitTexture_TexelSize.xy * 1.5), half3(.3, .59, .11)); }
            float4 F(Varyings i) : SV_Target
            {
                float2 u = i.texcoord; half a = L(u, -1, -1), b = L(u, 0, -1), c = L(u, 1, -1), d = L(u, -1, 0), f = L(u, 1, 0), g = L(u, -1, 1), h = L(u, 0, 1), k = L(u, 1, 1);
                float gx = (c + 2 * f + k - a - 2 * d - g) * .25, gy = (g + 2 * h + k - a - 2 * b - c) * .25; return float4(gx * gx, gy * gy, gx * gy, 1);
            }
            ENDHLSL
        }

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
        float4 _Touche;   // x rayon en pixels a 1080 lignes, y nettete, z force, w saturation
        float Inverse(float2 uv) { return _ZBufferParams.z * SampleSceneDepth(uv) + _ZBufferParams.w; }
        ENDHLSL

        // Touche (Kuwahara anisotrope a huit secteurs), a demi-taille.
        Pass
        {
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex Vert
            #pragma fragment F
            TEXTURE2D_X(_Tenseur); float4 _Tenseur_TexelSize;
            #define N 20
            half3 Touche(float2 uv, float rayon)
            {
                float2 o = _Tenseur_TexelSize.xy; float3 t = 0;
                t += SAMPLE_TEXTURE2D_X_LOD(_Tenseur, sampler_LinearClamp, uv + o * float2(1.5, .5), 0).xyz; t += SAMPLE_TEXTURE2D_X_LOD(_Tenseur, sampler_LinearClamp, uv + o * float2(-.5, 1.5), 0).xyz;
                t += SAMPLE_TEXTURE2D_X_LOD(_Tenseur, sampler_LinearClamp, uv + o * float2(-1.5, -.5), 0).xyz; t += SAMPLE_TEXTURE2D_X_LOD(_Tenseur, sampler_LinearClamp, uv + o * float2(.5, -1.5), 0).xyz; t *= .25;
                float r = sqrt(max((t.x - t.y) * (t.x - t.y) + 4 * t.z * t.z, 0)), l1 = .5 * (t.x + t.y + r), l2 = .5 * (t.x + t.y - r); float2 v0 = float2(l1 - t.x, -t.z);
                float2 dir = dot(v0, v0) > 1e-12 ? normalize(v0) : float2(0, 1); float A = l1 + l2 > 1e-6 ? r / (l1 + l2) : 0; float a = rayon * (1 + A), b = rayon / (1 + A);
                float zeta = 2 / max(rayon, 1), sn = sin(PI / 8), eta = (zeta + cos(PI / 8)) / (sn * sn);
                float4 nA = 1e-6, nB = 1e-6, rA = 0, rB = 0, gA = 0, gB = 0, bA = 0, bB = 0, qA = 0, qB = 0;
                [unroll] for (int k = 0; k < N; k++)
                {
                    float d = k == 0 ? 0 : sqrt((k - .5) / (N - 1)), an = k * 2.399963; float2 p = d * float2(cos(an), sin(an)), v = .5 * p, e = p * float2(a, b);
                    half3 c = Oeil(uv + (dir * e.x + float2(-dir.y, dir.x) * e.y) * _BlitTexture_TexelSize.xy);
                    float2 vv = zeta - eta * v * v; float4 zA = max(0, float4(v.y, -v.x, -v.y, v.x) + vv.xyxy); float2 u = .70710678 * float2(v.x - v.y, v.x + v.y), uu = zeta - eta * u * u; float4 zB = max(0, float4(u.y, -u.x, -u.y, u.x) + uu.xyxy);
                    float4 wA = zA * zA, wB = zB * zB; float g = exp(-3.125 * dot(v, v)) / max(dot(wA + wB, 1), 1e-6); wA *= g; wB *= g; float q = dot(c, c);
                    nA += wA; nB += wB; rA += c.r * wA; rB += c.r * wB; gA += c.g * wA; gB += c.g * wB; bA += c.b * wA; bB += c.b * wB; qA += q * wA; qB += q * wB;
                }
                rA /= nA; gA /= nA; bA /= nA; rB /= nB; gB /= nB; bB /= nB;
                float4 fA = 1 / (1 + pow(max(255 * abs(qA / nA - (rA * rA + gA * gA + bA * bA)), 1e-5), .5 * _Touche.y)), fB = 1 / (1 + pow(max(255 * abs(qB / nB - (rB * rB + gB * gB + bB * bB)), 1e-5), .5 * _Touche.y));
                return half3(dot(rA, fA) + dot(rB, fB), dot(gA, fA) + dot(gB, fB), dot(bA, fA) + dot(bB, fB)) / max(dot(fA + fB, 1), 1e-6);
            }

            half4 F(Varyings i) : SV_Target
            {
                float prof = 1 / max(Inverse(i.texcoord), 1e-4);
                return half4(Touche(i.texcoord, _Touche.x * _BlitTexture_TexelSize.w / 1080 * lerp(1, .6, saturate(prof / 22))), 1);
            }
            ENDHLSL
        }

        // Touche recalee sur les contours de l'image, aretes eclaircies, creux et silhouettes a l'encre, couleur et grain de toile.
        Pass
        {
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex Vert
            #pragma fragment F
            TEXTURE2D_X(_Peint); float4 _Peint_TexelSize;
            float4 _Trait;    // x encre des silhouettes, y encre des creux, z lumiere des aretes, w epaisseur
            float4 _Ombres, _Lumieres;
            #define RECALAGE 90
            float Hasard(float2 p) { p = frac(p * float2(.1031, .1030)); p += dot(p, p.yx + 33.33); return frac((p.x + p.y) * p.x); }
            float Valeur(float2 p) { float2 a = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(Hasard(a), Hasard(a + float2(1, 0)), f.x), lerp(Hasard(a + float2(0, 1)), Hasard(a + 1), f.x), f.y); }
            // Quatre voisins de la demi-image, ponderes par leur ecart a la couleur nette : un contour ne bave pas d'un cote a l'autre.
            half3 Recaler(float2 uv, half3 brut)
            {
                float2 p = uv * _Peint_TexelSize.zw - .5, b = floor(p), f = p - b; float3 s = 0; float n = 0;
                [unroll] for (int k = 0; k < 4; k++)
                {
                    float2 q = float2(k & 1, k >> 1), g = lerp(1 - f, f, q); half3 c = SAMPLE_TEXTURE2D_X_LOD(_Peint, sampler_PointClamp, (b + q + .5) * _Peint_TexelSize.xy, 0).rgb, e = c - brut;
                    float w = (g.x * g.y + .02) * exp(-RECALAGE * dot(e, e)) + 1e-5; s += c * w; n += w;
                }
                return s / n;
            }

            half4 F(Varyings i) : SV_Target
            {
                float2 uv = i.texcoord; float ech = _BlitTexture_TexelSize.w / 1080; float ic = Inverse(uv), prof = 1 / max(ic, 1e-4);
                half3 brut = Oeil(uv), c = lerp(brut, Recaler(uv, brut), _Touche.z);

                float2 o = _BlitTexture_TexelSize.xy * _Trait.w * ech; float g = Inverse(uv - float2(o.x, 0)), d = Inverse(uv + float2(o.x, 0)), b = Inverse(uv - float2(0, o.y)), h = Inverse(uv + float2(0, o.y));
                float pres = 1 - smoothstep(9, 34, prof); float loin = 1 - min(min(g, d), min(b, h)) * prof, lap = (g + d + b + h) * prof - 4, saut = max(loin, max(max(g, d), max(b, h)) * prof - 1);
                float sil = smoothstep(.05, .2, loin), plat = 1 - smoothstep(.04, .14, saut);
                float creux = smoothstep(.0035, .02, lap) * plat, fuite = max(abs(g - d), abs(b - h)) * prof, arete = smoothstep(.003, .016, -lap) * plat * (1 - smoothstep(.012, .04, fuite)); // une surface qui fuit vers son bord n'est pas une arete
                float trace = .72 + .56 * Valeur(uv * _BlitTexture_TexelSize.zw / (ech * 21));
                c = lerp(c, c * _Ombres.rgb * .34, saturate(max(sil * _Trait.x, creux * _Trait.y) * pres * trace));
                c += arete * pres * _Trait.z * trace * c * (1.1 - c) * half3(1.1, 1, .86);

                half l = dot(c, half3(.3, .59, .11)); c = max(lerp(l, c, _Touche.w), 0); c *= lerp(_Ombres.rgb, _Lumieres.rgb, smoothstep(.12, .62, l)); c = lerp(c, c * c * (3 - 2 * c), .22); c *= 1 - float3(.15, .20, .30) * smoothstep(.7, 1, l);
                float2 px = uv * _BlitTexture_TexelSize.zw / ech; float toile = Valeur(px * float2(.09, .55)) + Valeur(px * float2(.55, .09)) - 1; c *= 1 + toile * _Ombres.w * pres;
                return half4(c * c, 1);
            }
            ENDHLSL
        }
    }
}
