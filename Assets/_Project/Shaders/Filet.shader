Shader "Halewater/Filet"
{
    Properties { _Vitesse ("Vitesse de chute, m par s", Float) = 1.5 }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent+10" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" } Blend One OneMinusSrcAlpha ZWrite Off Cull Back
            HLSLPROGRAM
            #pragma vertex V
            #pragma fragment F
            #include "Halewater.hlsl"
            CBUFFER_START(UnityPerMaterial) float _Vitesse; CBUFFER_END
            struct I { float4 p : SV_POSITION; float3 ws : TEXCOORD0; half3 n : TEXCOORD1; float2 uv : TEXCOORD2; };
            // Le filet fremit de plus en plus en tombant ; uv.y compte la longueur en metres depuis le bec.
            I V(float4 p : POSITION, half3 n : NORMAL, float2 uv : TEXCOORD0)
            {
                I o; float3 ws = TransformObjectToWorld(p.xyz); half3 nn = TransformObjectToWorldNormal(n);
                ws += nn * (.0035 * saturate(uv.y * 5) * sin(uv.y * 46 - _Time.y * 21 + ws.x * 60)); o.ws = ws; o.p = TransformWorldToHClip(ws); o.n = nn; o.uv = uv; return o;
            }
            half4 F(I i) : SV_Target
            {
                float t = _Time.y * _Vitesse; half a = SAMPLE_TEXTURE2D(_HBruit, sampler_HBruit, float2(i.uv.x * 7.3, i.uv.y * 1.3 - t * 1.3)).r, b = SAMPLE_TEXTURE2D(_HBruit, sampler_HBruit, float2(i.uv.x * 17 + .37, i.uv.y * 3.1 - t * 2.2)).r;
                half3 v = normalize(_WorldSpaceCameraPos - i.ws), n = normalize(i.n + half3(a - .5h, 0, b - .5h) * .9h); half nv = saturate(dot(n, v)), f = .04h + .96h * pow(1 - nv, 4);
                half ecume = smoothstep(.45h, .85h, a * .6h + b * .5h) * saturate(.25h + i.uv.y * 1.6h); half3 clair = Rue(half3(0, 1, 0), i.ws, .9h) + Rue(-v, i.ws, .9h);
                half al = saturate(f * .8h + ecume * .38h + .12h); half3 c = Rue(reflect(-v, n), i.ws, .12h) * f + clair * (.42h * ecume + .05h);
                return half4(lerp(c, Brume(c, i.ws) * al, .5h), al);
            }
            ENDHLSL
        }
    }
}
