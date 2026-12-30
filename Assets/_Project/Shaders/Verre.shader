Shader "Halewater/Verre"
{
    Properties { _Couleur ("Couleur", Vector) = (.9,.6,.3,.08) }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent+20" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" } Blend One OneMinusSrcAlpha ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma vertex V
            #pragma fragment F
            #include "Halewater.hlsl"
            CBUFFER_START(UnityPerMaterial) half4 _Couleur; CBUFFER_END
            struct I { float4 p : SV_POSITION; float3 ws : TEXCOORD0; half3 n : TEXCOORD1; };
            I V(float4 p : POSITION, half3 n : NORMAL) { I o; o.ws = TransformObjectToWorld(p.xyz); o.p = TransformWorldToHClip(o.ws); o.n = TransformObjectToWorldNormal(n); return o; }
            half4 F(I i) : SV_Target { half3 v = normalize(_WorldSpaceCameraPos - i.ws), n = normalize(i.n); if (dot(n, v) < 0) n = -n; half F = .04h + .96h * pow(1 - saturate(dot(n, v)), 5); half s = SAMPLE_TEXTURE2D(_HBruit, sampler_HBruit, i.ws.xy * 3 + i.ws.z).r; return half4(Rue(reflect(-v, n), i.ws, .08h) * F + _Couleur.rgb * _HLampes.rgb * (_Couleur.a * (.4h + s)), F + _Couleur.a * .6h); }
            ENDHLSL
        }
    }
}
