Shader "Halewater/Feu"
{
    // Langues de feu courtes sur un lit de braises. Sommet = pied, uv coin ; rouge graine, vert taille.
    Properties { _Haut ("Hauteur", Float) = .34 _Large ("Largeur", Float) = .17 _Force ("Eclat", Float) = 1.7 }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent+10" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            Blend One One ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma vertex V
            #pragma fragment F
            #include "Halewater.hlsl"
            CBUFFER_START(UnityPerMaterial) float _Haut, _Large, _Force; CBUFFER_END
            struct I { float4 p : SV_POSITION; float2 uv : TEXCOORD0; half2 g : TEXCOORD1; };
            I V(float4 p : POSITION, float2 uv : TEXCOORD0, half4 c : COLOR)
            {
                I o; float3 w = TransformObjectToWorld(p.xyz); float3 d = UNITY_MATRIX_V[0].xyz; d = normalize(float3(d.x, 0, d.z)); half e = c.g * (.8 + .3 * sin(_Time.y * 2.1 + c.r * 40));
                w += d * ((uv.x - .5) * _Large * c.g) + float3(0, uv.y * _Haut * e, 0); o.p = TransformWorldToHClip(w); o.uv = uv; o.g = c.rg; return o;
            }
            half4 F(I i) : SV_Target
            {
                float t = _Time.y; float2 q = i.uv; half b1 = SAMPLE_TEXTURE2D(_HBruit, sampler_HBruit, float2(q.x * .16 + i.g.x * 7, q.y * .2 - t * .42 + i.g.x * 3)).r - .5h, b2 = SAMPLE_TEXTURE2D(_HBruit, sampler_HBruit, float2(q.x * .45 + i.g.x * 11, q.y * .4 - t * .85)).r - .5h;
                half x = (q.x - .5h) * 2 + (b1 * 1.7h + b2 * .7h) * q.y; half large = .72h * pow(saturate(1 - q.y), .62h) * smoothstep(-.12h, .16h, q.y); half f = smoothstep(large, large * .25h, abs(x)) * smoothstep(1, .55h, q.y - b2 * .5h);
                half coeur = f * f * (1 - q.y * .85h); half3 c = half3(1, .27, .035) * f * .55h + half3(1, .62, .2) * coeur; c += half3(.03, .06, .2) * (f * smoothstep(.22h, 0, q.y));
                return half4(c * (_Force * f), 0);
            }
            ENDHLSL
        }
    }
}
