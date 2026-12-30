Shader "Halewater/Flaque"
{
    // Eau claire sur les paves : fond visible de face, rue renversee au ras du sol.
    Properties { _Trouble ("Couleur de l'eau", Vector) = (.055,.045,.032,1) _Fond ("Profondeur ou l'eau devient opaque", Float) = .09 _Ride ("Force des rides", Range(0,.2)) = .012 }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent-50" "RenderType"="Transparent" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            Blend One OneMinusSrcAlpha ZWrite Off
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex V
            #pragma fragment F
            #pragma multi_compile_fragment _ _MAIN_LIGHT_SHADOWS_CASCADE
            #include "Halewater.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareOpaqueTexture.hlsl"
            CBUFFER_START(UnityPerMaterial) half4 _Trouble; float _Fond; half _Ride; CBUFFER_END
            struct I { float4 p : SV_POSITION; float3 ws : TEXCOORD0; half4 l : TEXCOORD1; };
            I V(float4 p : POSITION, half4 l : TEXCOORD1) { I o; o.ws = TransformObjectToWorld(p.xyz); o.p = TransformWorldToHClip(o.ws); o.l = l; return o; }
            half3 Miroir(float3 ws, half3 r, half3 repli, float bruit)
            {
                float pas = .16 * (1 + bruit * .5), t = pas; [loop] for (int k = 0; k < 26; k++)
                {
                    float4 h = TransformWorldToHClip(ws + r * t); if (h.w < .05) break; float2 uv = h.xy / h.w * .5 + .5;
                    #if UNITY_UV_STARTS_AT_TOP
                    uv.y = 1 - uv.y;
                    #endif
                    if (any(uv < 0) || any(uv > 1)) break; float z = LinearEyeDepth(SampleSceneDepth(uv), _ZBufferParams), dz = h.w - z;
                    if (dz > 0 && dz < pas * 1.6 + .1) { float2 b = min(uv, 1 - uv); half fondu = saturate(min(b.x, b.y) * 9); return lerp(repli, min(SampleSceneColor(uv), 12), fondu); }
                    pas *= 1.17; t += pas;
                }
                return repli;
            }
            half4 F(I i) : SV_Target
            {
                float3 e = i.ws - _WorldSpaceCameraPos; half3 v = -normalize(e); float2 uv = GetNormalizedScreenSpaceUV(i.p); float z = LinearEyeDepth(SampleSceneDepth(uv), _ZBufferParams); float fond = max(0, (z - i.p.w) / max(i.p.w, .01)) * abs(e.y);
                float2 a = i.ws.xz * .9 + _Time.y * .013, b = i.ws.zx * 1.7 - _Time.y * .017; half2 g = half2(SAMPLE_TEXTURE2D(_HBruit, sampler_HBruit, a).r - SAMPLE_TEXTURE2D(_HBruit, sampler_HBruit, a + float2(.013, 0)).r, SAMPLE_TEXTURE2D(_HBruit, sampler_HBruit, b).r - SAMPLE_TEXTURE2D(_HBruit, sampler_HBruit, b + float2(0, .013)).r);
                half3 n = normalize(half3(g.x * _Ride * 8, 1, g.y * _Ride * 8)); half F = .02h + .98h * pow(1 - saturate(dot(n, v)), 5); half3 r = reflect(-v, n); r.y = abs(r.y) + .001h;
                half3 refl = Miroir(i.ws, r, Rue(r, i.ws, .03h), Hasard(i.p.xy)); Light l = GetMainLight(TransformWorldToShadowCoord(i.ws)); l.shadowAttenuation = OmbreSoleil(l.shadowAttenuation, i.ws); half3 h = normalize(l.direction + v); refl += l.color * (l.shadowAttenuation * min(GGX(saturate(dot(n, h)), .012h), 400) * .25h);
                half rive = smoothstep(0, .006, fond), tr = (1 - exp(-fond / _Fond * 1.6)) * .85h; half3 corps = _Trouble.rgb * (i.l.rgb * _HJour.rgb + l.color * (l.shadowAttenuation * saturate(l.direction.y)));
                half al = lerp(tr, 1, F) * rive; half3 c = (corps * tr * (1 - F) + refl * F) * rive; return half4(lerp(c, Brume(c, i.ws), al), al);
            }
            ENDHLSL
        }
    }
}
