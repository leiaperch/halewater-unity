Shader "Halewater/Vapeur"
{
    // Bouffees qui montent d'une source : sommet = origine, uv coin, couleur : graine, taille.
    Properties { _Monte ("Hauteur parcourue", Float) = 6 _Taille ("Taille a la source et en haut", Vector) = (.3,1.6,0,0) _Vie ("Duree en secondes", Float) = 9 _Derive ("Derive au vent", Vector) = (.9,0,.35,0) _Couleur ("Couleur et opacite", Vector) = (1,1,1,.3) }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent" "RenderType"="Transparent" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            Blend One OneMinusSrcAlpha ZWrite Off Cull Off
            HLSLPROGRAM
            #pragma target 4.5
            #pragma vertex V
            #pragma fragment F
            #include "Halewater.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            CBUFFER_START(UnityPerMaterial) float _Monte, _Vie; float4 _Taille, _Derive; half4 _Couleur; CBUFFER_END
            struct A { float4 p : POSITION; float2 uv : TEXCOORD0; half4 c : COLOR; };
            struct I { float4 p : SV_POSITION; float3 ws : TEXCOORD0; float2 uv : TEXCOORD1; half3 k : TEXCOORD2; };
            I V(A i)
            {
                I o; float t = frac(_Time.y / _Vie + i.c.r); float3 w = TransformObjectToWorld(i.p.xyz); w += float3(0, _Monte * t, 0) + _Derive.xyz * (t * t * _Monte * .5) + .25 * t * float3(sin(i.c.g * 40 + t * 5), 0, cos(i.c.b * 40 + t * 4)) * _Taille.y;
                float s = lerp(_Taille.x, _Taille.y, pow(t, .7)) * (.7 + .6 * i.c.g), a = i.c.b * 6.28 + t * (i.c.g - .5) * 2; float2 q = i.uv * 2 - 1; q = float2(q.x * cos(a) - q.y * sin(a), q.x * sin(a) + q.y * cos(a)) * s;
                w += UNITY_MATRIX_V[0].xyz * q.x + UNITY_MATRIX_V[1].xyz * q.y; o.ws = w; o.p = TransformWorldToHClip(w); o.uv = i.uv; o.k = half3(smoothstep(0, .12, t) * pow(1 - t, 1.4), i.c.g, i.c.b); return o;
            }
            half4 F(I i) : SV_Target
            {
                float2 q = i.uv * 2 - 1; half n = SAMPLE_TEXTURE2D(_HBruit, sampler_HBruit, i.uv * .33 + i.k.yz * 7 + _Time.y * .008).r * .6h + SAMPLE_TEXTURE2D(_HBruit, sampler_HBruit, i.uv * .81 + i.k.zy * 5 - _Time.y * .013).r * .4h; half b = saturate(1 - dot(q, q)); half a = saturate(b * b * smoothstep(.25h, .75h, n + b * .25h)) * i.k.x * _Couleur.a;
                float z = LinearEyeDepth(SampleSceneDepth(GetNormalizedScreenSpaceUV(i.p)), _ZBufferParams); a *= saturate((z - i.p.w) * .8) * saturate(i.p.w * .5 - .2);
                half3 v = normalize(i.ws - _WorldSpaceCameraPos); half s = saturate(dot(v, _HSoleilDir.xyz)); half3 c = _Couleur.rgb * (_HBrume.rgb * 1.15h + GetMainLight().color * (.035h + .16h * pow(s, 6)) * (.6h + .8h * n)); return half4(Brume(c, i.ws) * a, a);
            }
            ENDHLSL
        }
    }
}
