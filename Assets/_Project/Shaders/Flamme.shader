Shader "Halewater/Flamme"
{
    // Flamme de chandelle et son halo, tournee vers l'oeil. Sommet = pied de la flamme, uv coin, rouge graine.
    Properties { _Haut ("Hauteur", Float) = .055 _Force ("Eclat", Float) = 14 }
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
            CBUFFER_START(UnityPerMaterial) float _Haut, _Force; CBUFFER_END
            struct I { float4 p : SV_POSITION; float2 uv : TEXCOORD0; half g : TEXCOORD1; };
            I V(float4 p : POSITION, float2 uv : TEXCOORD0, half4 c : COLOR) { I o; float3 w = TransformObjectToWorld(p.xyz); float2 q = uv * 2 - 1; w += (UNITY_MATRIX_V[0].xyz * q.x + float3(0, 1, 0) * q.y) * _Haut * 4; o.p = TransformWorldToHClip(w); o.uv = q * 4; o.g = c.r; return o; }
            half4 F(I i) : SV_Target
            {
                float2 q = i.uv; q.x += .12 * sin(_Time.y * 5 + i.g * 30 + q.y * 2) * saturate(q.y); half y = q.y * .5h + .5h; half l = .34h * sqrt(saturate(y)) * (1 - y) * 2.2h; half f = (y > 0 && y < 1) ? smoothstep(l, l * .35h, abs(q.x)) : 0; half3 c = lerp(half3(1, .42, .1), half3(1, .8, .45), f) * f * _Force * Battement(i.g * 30); half r = length(i.uv) * .25h; c += half3(1, .5, .17) * (pow(saturate(1 - r), 3) * .22h); return half4(c, 0);
            }
            ENDHLSL
        }
    }
}
