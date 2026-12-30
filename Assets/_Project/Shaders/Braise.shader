Shader "Halewater/Braise"
{
    // Charbon qui brule. Vert du sommet : chaleur ; le coeur respire, la cendre se pose sur le dessus.
    Properties { [NoScaleOffset] _BaseMap ("Charbon", 2D) = "grey" {} _Eclat ("Eclat", Float) = 9 }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        HLSLINCLUDE
        #include "Halewater.hlsl"
        TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
        CBUFFER_START(UnityPerMaterial) float _Eclat; CBUFFER_END
        ENDHLSL
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex V
            #pragma fragment F
            struct A { float4 p : POSITION; half3 n : NORMAL; float2 uv : TEXCOORD0; half4 c : COLOR; half4 l : TEXCOORD1; };
            struct I { float4 p : SV_POSITION; float3 ws : TEXCOORD0; half3 n : TEXCOORD1; float2 uv : TEXCOORD2; half4 c : TEXCOORD3; half4 l : TEXCOORD4; };
            I V(A i) { I o; o.ws = TransformObjectToWorld(i.p.xyz); o.n = TransformObjectToWorldNormal(i.n); o.p = TransformWorldToHClip(o.ws); o.uv = i.uv; o.c = i.c; o.l = i.l; return o; }
            half4 F(I i) : SV_Target
            {
                half3 n = normalize(i.n); half g = Lum(SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv * 3).rgb); float2 q = i.ws.xz + i.ws.y * .7;
                half b1 = SAMPLE_TEXTURE2D(_HBruit, sampler_HBruit, q * 1.1 + float2(.021, .013) * _Time.y).r, b2 = SAMPLE_TEXTURE2D(_HBruit, sampler_HBruit, q * 5.3 - float2(.03, .017) * _Time.y).r;
                half souffle = .86h + .14h * sin(_Time.y * .9 + b1 * 5), T = saturate(i.c.g * (.8h + .6h * b1) * souffle - g * .35h + (b2 - .5h) * .45h);
                half cendre = saturate(n.y * 1.4h - .35h) * smoothstep(.35h, .7h, b2) * saturate(i.c.g * 1.4h); half3 alb = lerp(.018h + g * .05h, half3(.23, .215, .2), cendre * .75h);
                half3 feu = half3(1, .19, .018) * smoothstep(.12h, .75h, T) + half3(.35, .38, .1) * smoothstep(.55h, 1, T); half3 v = normalize(_WorldSpaceCameraPos - i.ws);
                half3 c = alb * (i.l.rgb * _HJour.rgb + _HLampes.rgb * (_HLampes.w * Lueurs(i.l.a) * .3h)) + feu * (_Eclat * T * (1 - cendre * .7h) * (.75h + .25h * saturate(dot(n, v))));
                return half4(Brume(c, i.ws), 1);
            }
            ENDHLSL
        }
        Pass
        {
            Tags { "LightMode"="DepthOnly" }
            ColorMask R
            HLSLPROGRAM
            #pragma vertex V
            #pragma fragment F
            float4 V(float4 p : POSITION) : SV_POSITION { return TransformObjectToHClip(p.xyz); }
            half F(float4 p : SV_POSITION) : SV_Target { return p.z; }
            ENDHLSL
        }
    }
}
