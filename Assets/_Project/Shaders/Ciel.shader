Shader "Halewater/Ciel"
{
    // Photo du couchant, demi-voute : v 0 a l'horizon, 1 au zenith. Elle est relevee pour que la lueur passe au-dessus des toits.
    Properties { _Photo ("Photo", 2D) = "grey" {} _Tour ("Azimut du soleil dans la scene, en tours", Float) = 0 _Leve ("Relevement, en part de voute", Float) = .06 _Gain ("Gain", Vector) = (1,1,1,1) }
    SubShader
    {
        Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" }
        Cull Off ZWrite Off
        Pass
        {
            HLSLPROGRAM
            #pragma vertex V
            #pragma fragment F
            #include "Halewater.hlsl"
            TEXTURE2D(_Photo); SAMPLER(sampler_Photo); CBUFFER_START(UnityPerMaterial) float _Tour, _Leve; half4 _Gain; CBUFFER_END
            struct I { float4 p : SV_POSITION; float3 d : TEXCOORD0; };
            I V(float4 p : POSITION) { I o; o.p = TransformObjectToHClip(p.xyz); o.d = p.xyz; return o; }
            half4 F(I i) : SV_Target
            {
                float3 d = normalize(i.d); float u = atan2(d.x, d.z) / 6.2831853, e = asin(clamp(d.y, -1, 1)) / 1.5707963; float v = e <= _Leve ? e / max(_Leve, .001) * .012 : .012 + (e - _Leve) / (1 - _Leve) * .986;
                half3 c = SAMPLE_TEXTURE2D_LOD(_Photo, sampler_Photo, float2(frac(u - _Tour + .5), clamp(v, .003, .997)), 0).rgb * _Gain.rgb; half s = saturate(dot(d, _HSoleilDir.xyz)); c += _HBrumeSoleil.rgb * (pow(s, 90) * .9h + pow(s, 900) * 6);
                half bas = exp(-max(e, 0) * 16); half s2 = s * s; c = lerp(c, lerp(_HBrume.rgb, _HBrumeSoleil.rgb, s2 * s2 * .65h + .35h * pow(s, 24)), bas * .8h); return half4(min(c, 60), 1);
            }
            ENDHLSL
        }
    }
}
