Shader "Halewater/Lueur"
{
    // Fond eclaire d'une salle qu'on ne visite pas.
    Properties { _Couleur ("Couleur", Vector) = (1,.55,.22,1) }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Geometry" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" } Cull Off
            HLSLPROGRAM
            #pragma vertex V
            #pragma fragment F
            #include "Halewater.hlsl"
            CBUFFER_START(UnityPerMaterial) half4 _Couleur; CBUFFER_END
            struct I { float4 p : SV_POSITION; float3 ws : TEXCOORD0; float2 uv : TEXCOORD1; };
            I V(float4 p : POSITION, float2 uv : TEXCOORD0) { I o; o.ws = TransformObjectToWorld(p.xyz); o.p = TransformWorldToHClip(o.ws); o.uv = uv; return o; }
            half4 F(I i) : SV_Target { half n = SAMPLE_TEXTURE2D(_HBruit, sampler_HBruit, i.uv * .4).r; half g = exp(-3 * dot(i.uv - half2(.5, .35), i.uv - half2(.5, .35)) * 2); return half4(Brume(_Couleur.rgb * (_Couleur.a * g * (.6h + .8h * n)), i.ws), 1); }
            ENDHLSL
        }
    }
}
